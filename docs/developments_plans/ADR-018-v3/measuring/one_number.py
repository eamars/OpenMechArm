"""What is left at a holder from one single number of the arm: how far the tool face stands out along J6, and the same for J5. python docs/developments_plans/ADR-018-v3/measuring/one_number.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import table, parts

if __name__ == "__main__":
    table.begin()
    for label, numbers in (("along J6", [46]), ("along J5", [38]), ("along J1 to J4", [6, 14, 22, 30])):
        m, w = parts.one((label, numbers, "100 on plate and posts"))
        print(f"{label}: at a holder {m[3]:.3f} mm, at worst {w[3]:.3f}; over the plate {m[0]:.3f}, {w[0]:.3f}")
