// Six joints for one millisecond: motor, strain wave gear, and the drive's loops as EYOU describes them. The arm between them is a weight that sim/soft_gears.py gives for this millisecond.
// All angles, speeds and torques are at the output (motor side times or divided by 101). One joint like this by itself, and where every figure comes from:
// docs/developments_plans/ADR-006-shoulder_motor/under-load/joint.c.
#include <math.h>
#include <string.h>

#define MOST 6
#define COUNTS 524288.0
#define TURN 6.283185307179586

typedef struct {
    double jm;                      // kg m2: rotor and gear's input
    double k1, k2, k3, t1, t2;      // the gear as a spring, N m/rad; N m at which it gets stiffer
    double damp;                    // N m s/rad
    double f0, stick;               // friction of the motor's side, N m; and as it breaks loose, times that
    double fv, pv;                  // friction that grows with speed: fv * v^pv
    double fl;                      // friction behind the gear, in the output's bearing and seal, N m
    double error, place;            // how unevenly the gear turns, twice a turn of the motor: rad, up and down; and where on that it stands at 0
    double cog;                     // N m, 120 a turn of the motor
    double kp, ff, kv, ti;          // the drive: 1/s; share of the target's speed; N m s/rad; s
} gear_t;

typedef struct {
    double pm, vm, pl, vl;          // rad and rad/s: motor's side, output
    double zm, zl;                  // how far the bristles of both frictions are bent, rad
    double sum, filtered, torque;   // N m: the speed loop's integrator, the filter behind it, the motor
    double seen;                    // rad/s: the motor's speed as the drive has it
    double gives;                   // N m in the gear
    double how;                     // 0: the brake holds the motor; 1: nothing does; 2: the drive
} state_t;

static double slides(double z, double v, double from, double to) {
    double a = fabs(z);
    if (z * v < 0 || a <= from) return 0;
    if (a >= to) return 1;
    return 0.5 + 0.5 * sin(TURN / 2 * (a - (to + from) / 2) / (to - from));
}

static double rounded(double x) { return floor(x / TURN * COUNTS + 0.5) * TURN / COUNTS; }

double spring(const gear_t *g, double wound) {
    double a = fabs(wound), x1 = g->t1 / g->k1, x2 = x1 + (g->t2 - g->t1) / g->k2;
    double t = a < x1 ? g->k1 * a : a < x2 ? g->t1 + g->k2 * (a - x1) : g->t2 + g->k3 * (a - x2);
    return wound < 0 ? -t : t;
}

double uneven(const gear_t *g, double motor) { return g->error * sin(2 * 101 * motor + g->place); }

// friction that sticks: LuGre with Stribeck, and below 0.7 of the sliding friction a pure spring, as real friction does not creep under a tremble (Dupont and others, 2002)
static double sticks(double *z, double v, double slide, double stick, double inertia, double dt) {
    const double creep = TURN / 360 / 101, vs = 4.1 / 101;
    double a = fabs(v), fall = exp(-(a / vs) * (a / vs)), curve = slide * (1 + (stick - 1) * fall), s0 = slide * stick / creep;
    double dz = v - slides(*z, v, 0.7 * slide / s0, curve / s0) * s0 * a / curve * *z;
    *z += dz * dt;
    return s0 * *z + 1.2 * sqrt(s0 * inertia) * fall * dz;
}

// moves: how a push at each joint speeds up all of them, 1/(kg m2), rows of n. holds: N m that each joint has to give so that nothing speeds up. before, target: rad, straight in between.
// most: N m each motor may give with its angle falling, and rising
void soft_gears(const gear_t *gears, state_t *states, int n, const double *moves, const double *holds, const double *before, const double *target, const double *most, double seconds, int steps) {
    const double dt = seconds / steps;
    const int loop = (int) (125e-6 / dt + 0.5);                 // speed loop 8 kHz, position loop 4 kHz
    double wants[MOST], speed[MOST] = {0};
    for (int i = 0; i < steps; i++) {
        double pushes[MOST];
        for (int j = 0; j < n; j++) {
            const gear_t *g = &gears[j];
            state_t *s = &states[j];
            if (i % loop == 0) {
                if (i % (2 * loop) == 0) {
                    double way = target[j] - before[j];
                    speed[j] = g->kp * (before[j] + way * i / steps - rounded(s->pl)) + g->ff * way / seconds;
                }
                s->seen += (s->vm - s->seen) * (1 - exp(-TURN * 800 * 125e-6));
                double e = speed[j] - s->seen, want = g->kv * e + s->sum, least = -most[2 * j], top = most[2 * j + 1];
                if (s->how == 2 && !((want > top && e > 0) || (want < least && e < 0))) s->sum += g->kv / g->ti * e * 125e-6;
                wants[j] = s->how < 2 ? 0 : want > top ? top : want < least ? least : want;
            }
            s->filtered += (wants[j] - s->filtered) * TURN * 800 * dt;
            s->torque += (s->filtered - s->torque) * TURN * 1200 * dt;
            s->gives = spring(g, s->pm + uneven(g, s->pm) - s->pl) + g->damp * (s->vm - s->vl);
            double friction = sticks(&s->zm, s->vm, g->f0, g->stick, g->jm, dt) + (s->vm != 0 ? g->fv * pow(fabs(s->vm), g->pv) * (s->vm > 0 ? 1 : -1) : 0);
            double bearing = sticks(&s->zl, s->vl, g->fl, 1.3, 1 / moves[j * n + j], dt);
            pushes[j] = s->gives - bearing - holds[j];
            if (s->how == 0) {
                s->vm = 0;
            } else {
                s->vm += (s->torque + g->cog * sin(120 * 101 * s->pm) - s->gives - friction) / g->jm * dt;
                s->pm += s->vm * dt;
            }
        }
        for (int j = 0; j < n; j++) {
            double a = 0;
            for (int k = 0; k < n; k++) a += moves[j * n + k] * pushes[k];
            states[j].vl += a * dt;
        }
        for (int j = 0; j < n; j++) states[j].pl += states[j].vl * dt;
    }
}
