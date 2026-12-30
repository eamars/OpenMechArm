// One joint by itself: motor, strain wave gear as a spring, friction that sticks, a weight on a lever, and the drive's three loops as EYOU describes them.
// All angles, speeds and torques are at the output (motor side times or divided by 101), lifting is positive. Called by creep.py.
//
//   motor:  Jm * a = torque - gear - friction(motor speed)          friction: LuGre with Stribeck, grows with the torque in the gear. `plastic` > 0: below that share of the
//                                                                    sliding friction it is a pure spring (Dupont and others, 2002). Plain LuGre creeps under tiny vibration, which real friction does not
//   load:   Jl * a = gear - weight - friction(output bearing)
//   gear:   spring in three steps (Harmonic Drive's K1, K2, K3, scaled) with a little damping, and an angle error twice a turn of the motor
//   drive:  target every 2 ms -> straight line between -> mean over 4 ms -> position loop (P) -> speed loop (PI, on the motor's encoder) -> filters -> current loop
#include <math.h>
#include <string.h>

typedef struct {
    double jm, jl;                  // kg m2
    double k1, k2, k3, t1, t2;      // N m/rad; N m at which the spring gets stiffer
    double damp;                    // of the gear, N m s/rad
    double weight;                  // N m
    double f0, share;               // friction without load, N m; and part of the gear's torque that comes on top (sliding)
    double stick;                   // static friction over sliding friction
    double vs;                      // Stribeck speed, rad/s at the output
    double creep;                   // rad the motor side gives before it breaks loose, at the output
    double fv, pv;                  // friction that grows with speed: fv * v^pv, v at the output
    double fl;                      // friction of the output's bearing and seal, N m
    double error;                   // gear error, rad at the output (amplitude), twice a turn of the motor
    double cog;                     // cogging, N m at the output (amplitude), 120 a turn of the motor
    double kp;                      // position loop, 1/s
    double kv, ti;                  // speed loop: N m s/rad, s
    double ff;                      // speed feed forward, 0 to 1
    double most, least;             // torque limits, lifting and lowering, before friction, N m
    double side;                    // 0: position from the motor's encoder; 1: from the output's
    double brake;                   // s: until then the motor's shaft is held
    double start;                   // torque the motor starts with, N m (what the drive's integrator holds)
    double noise;                   // counts of the output encoder, peak, white
    double lag;                     // the drive calls a fault when target and feedback are further apart, rad (0: never)
    double plastic;                 // 0: plain LuGre; else the share of the sliding friction below which nothing slides
} joint_t;

#define COUNTS 524288.0
#define TURN 6.283185307179586

// how much of the bristles' bend is sliding: 0 below `from`, 1 from `to` on
static double slides(double z, double v, double from, double to) {
    double a = fabs(z);
    if (z * v < 0 || a <= from) return 0;
    if (a >= to) return 1;
    return 0.5 + 0.5 * sin(TURN / 2 * (a - (to + from) / 2) / (to - from));
}

static double rounded(double x, double counts) { return floor(x / TURN * counts + 0.5) * TURN / counts; }

// profile: pairs (time, target) in s and rad, straight in between. out: every `every` steps: target, output, motor, torque of the motor, friction, torque in the gear. Returns the time of a lag fault, or -1
double run(const joint_t *j, const double *profile, int points, double seconds, double dt, int every, float *out) {
    double pm = 0, vm = 0, pl = 0, vl = 0, zm = 0, zl = 0;
    double sum = j->start, wanted = j->start, filtered = j->start, torque = j->start, speed_f = 0;
    double hist[64] = {0}, target_old = 0, target_new = 0, speed_ref = 0, command = 0, mean = 0;
    int at = 0, n = (int) (seconds / dt + 0.5), rows = 0;
    unsigned seed = 12345u;
    double fault = -1;

    // the gear is wound up by the weight already: the motor side stands where the load is at nought
    double left = j->weight, wind = 0;
    if (left > j->t2) wind = j->t1 / j->k1 + (j->t2 - j->t1) / j->k2 + (left - j->t2) / j->k3;
    else if (left > j->t1) wind = j->t1 / j->k1 + (left - j->t1) / j->k2;
    else wind = left / j->k1;
    double base = wind;                                 // the motor's angle is counted from here
    pm = wind;

    const int control = (int) (125e-6 / dt + 0.5), slow = 2, cycle = 16;      // speed loop 8 kHz, position loop 4 kHz, a target every 2 ms
    int k = 0;                                          // control steps
    double zero = j->error * 0.0;
    for (int i = 0; i < n; i++) {
        double t = i * dt;
        if (i % control == 0) {
            if (k % cycle == 0) {                       // a new target from the bus, in whole counts
                while (at + 1 < points && profile[2 * (at + 1)] <= t) at++;
                double want = profile[2 * at + 1];
                if (at + 1 < points) {
                    double t0 = profile[2 * at], t1 = profile[2 * at + 2];
                    want += (profile[2 * at + 3] - want) * (t - t0) / (t1 - t0);
                }
                target_old = target_new;
                target_new = rounded(want, COUNTS);
            }
            if (k % slow == 0) {
                double line = target_old + (target_new - target_old) * (double) (k % cycle) / cycle;      // straight between the two last targets
                memmove(hist + 1, hist, 15 * sizeof(double));
                hist[0] = line;                         // 16 of these, 0.25 ms apart: the mean over 4 ms
                double before = mean;
                mean = 0;
                for (int h = 0; h < 16; h++) mean += hist[h] / 16;
                seed = seed * 1664525u + 1013904223u;
                double rough = j->noise * ((double) seed / 4294967296.0 * 2 - 1) * TURN / COUNTS;
                double from = j->side > 0.5 ? rounded(pl, COUNTS) + rough : rounded(pm - base, COUNTS * 101);
                command = mean;
                speed_ref = j->kp * (command - from) + j->ff * (mean - before) / (slow * 125e-6);
                if (j->lag > 0 && fault < 0 && fabs(command - from) > j->lag) fault = t;
            }
            speed_f += (vm - speed_f) * (1 - exp(-TURN * 800 * 125e-6));
            double e = speed_ref - speed_f;
            double want = j->kv * e + sum;
            if (!((want > j->most && e > 0) || (want < -j->least && e < 0))) sum += j->kv / j->ti * e * 125e-6;
            wanted = want > j->most ? j->most : want < -j->least ? -j->least : want;
            k++;
        }
        filtered += (wanted - filtered) * TURN * 800 * dt;
        torque += (filtered - torque) * TURN * 1200 * dt;

        double turned = 101 * pm;
        double twist = pm + j->error * sin(2 * turned) - zero - pl, left_t = fabs(twist), g;
        double x1 = j->t1 / j->k1, x2 = x1 + (j->t2 - j->t1) / j->k2;
        g = left_t < x1 ? j->k1 * left_t : left_t < x2 ? j->t1 + j->k2 * (left_t - x1) : j->t2 + j->k3 * (left_t - x2);
        g = (twist < 0 ? -g : g) + j->damp * (vm - vl);

        double fc = j->f0 + j->share * fabs(g), fs = fc * j->stick, av = fabs(vm);
        double curve = fc + (fs - fc) * exp(-(av / j->vs) * (av / j->vs));
        double s0 = fs / j->creep, part = j->plastic > 0 ? slides(zm, vm, j->plastic * fc / s0, curve / s0) : 1, dz = vm - part * s0 * av / curve * zm;
        double s1 = 0.6 * 2 * sqrt(s0 * j->jm);
        s1 *= exp(-(av / j->vs) * (av / j->vs));        // so that the bristles' damping does not make friction at speed
        zm += dz * dt;
        double friction = s0 * zm + s1 * dz + (av > 0 ? j->fv * pow(av, j->pv) * (vm > 0 ? 1 : -1) : 0);

        double bearing = 0;
        if (j->fl > 0) {
            double sl = j->fl * 1.3 / j->creep, al = fabs(vl), cl = j->fl * (1 + 0.3 * exp(-(al / j->vs) * (al / j->vs))), pl2 = j->plastic > 0 ? slides(zl, vl, j->plastic * j->fl / sl, cl / sl) : 1, dl = vl - pl2 * sl * al / cl * zl;
            zl += dl * dt;
            bearing = sl * zl + 0.6 * 2 * sqrt(sl * j->jl) * exp(-(al / j->vs) * (al / j->vs)) * dl;
        }
        if (t < j->brake) {
            vm = 0;
        } else {
            vm += (torque + j->cog * sin(120 * turned) - g - friction) / j->jm * dt;
            pm += vm * dt;
        }
        vl += (g - j->weight - bearing) / j->jl * dt;
        pl += vl * dt;
        if (i % every == 0) {
            float *r = out + 6 * rows++;
            r[0] = (float) command; r[1] = (float) pl; r[2] = (float) (pm - base); r[3] = (float) torque; r[4] = (float) friction; r[5] = (float) g;
        }
    }
    return fault;
}
