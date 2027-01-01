"""How long until the shoulder's motor is too hot, said in three ways: by the trend of its warmth, by a heat model that knows the load ahead, and by that model set right by the warmth so far.

Run:  python docs/developments_plans/ADR-022-operating_maps/warmth.py          half a minute; changes nothing

An hour of light work, 24 N·m at the shoulder, and then 2 kg held stretched out, 50 N·m. The joint that stands for the real one is the same heat model with less friction in its gear than is believed, 17 N·m and
not 23: EYOU gives no figure, so the model will be wrong by something like that until a joint has been measured.
"""
import math
import sys

import maps

LIGHT, HEAVY, HOUR, REAL = 24.0, 50.0, 30, 17.0     # N·m; N·m; an hour in steps of 2 minutes; N·m of friction


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    seen, ahead = maps.heat.looks(), [LIGHT] * HOUR + [HEAVY] * 200
    real = maps.warms(seen, ahead, REAL)

    def says(more):
        way = maps.warms(seen, ahead, more=more)
        return 2 * (len(way) - HOUR) if way[-1] > maps.OFF else math.inf
    print(f"After an hour of light work the motor is at {real[HOUR - 1]:.0f} °C. Then the arm holds 2 kg stretched out, and after {2 * (len(real) - HOUR)} minutes it switches itself off. What is said before:\n")
    print(f"{'asked after':<14}{'by the trend of 6 minutes':>28}{'by the model and the load ahead':>34}{'and set right by the warmth so far':>37}")
    for after in (0, 4, 10, 20):
        n = HOUR + after // 2
        rises = (real[n - 1] - real[n - 4]) / 6                                 # degrees a minute
        trend = after + (maps.OFF - real[n - 1]) / rises if rises > 0 else math.inf
        low, high = 0.4, 1.6                                                    # so many times the heat it believes in: which explains the warmth of now?
        for _ in range(7):
            more = (low + high) / 2
            low, high = (more, high) if maps.warms(seen, ahead[:n], more=more)[-1] < real[n - 1] else (low, more)
        print(f"{after:>4} minutes  {trend:>28.0f}{says(1.0):>34.0f}{says((low + high) / 2):>37.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
