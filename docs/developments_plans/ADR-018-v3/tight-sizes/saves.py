"""What each part costs one class looser, at both shops: python docs/developments_plans/ADR-018-v3/tight-sizes/saves.py
From the prices as the two pages took them apart on 31 December 2026 (../shop-prices/README.md). Both multiply the cutting by the class and leave material and fee."""
FACTOR = {"ISO": 1.0, "0.10": 1.1, "0.05": 1.3, "0.02": 2.5}
YUAN = 6.6621                       # for a US dollar, the European Central Bank's rate of 30 December 2026
# part: pieces, class now, class proposed, whether that hangs on the output's face being 0.05 flat; all its pieces at JLC in US$: price, of it cutting; at 嘉立创 in yuan the same.
# The cutting of the four holder's posts at 嘉立创 is reckoned: their material taken to grow with the pieces as it does at JLC
PARTS = {
    "Base plate": (1, "0.02", "0.10", False, (75.77, 45.31), (359.30, 180.00)),
    "Base top": (1, "0.02", "0.05", False, (65.39, 51.80), (286.74, 205.76)),
    "Shoulder bracket": (1, "0.02", "0.05", True, None, None),
    "Upper arm": (1, "0.02", "0.05", True, (239.53, 188.95), None),
    "Forearm": (1, "0.02", "0.05", True, (150.67, 122.31), (606.13, 439.20)),
    "Forearm's end wall": (1, "0.02", "0.05", False, (94.92, 78.56), (411.04, 314.81)),
    "Wrist bracket 1": (1, "0.02", "0.05", True, (197.50, 161.08), (881.76, 667.38)),
    "Wrist bracket 2": (1, "0.02", "0.05", True, (164.36, 133.67), (734.45, 553.85)),
    "Tool holder, post": (4, "0.05", "0.10", False, (98.36, 83.00), (499.84, 409.20)),
    "Centring plug, thick": (1, "0.02", "0.05", False, (34.96, 30.34), (134.31, 107.16)),
    "Centring plug, thin": (1, "0.02", "0.05", False, (33.30, 29.06), (127.60, 102.60)),
}
total = {}
for part, (pieces, now, then, hangs, *shops) in PARTS.items():
    line = f"{part:<22} {pieces}  ±{now} -> ±{then}  "
    for shop, price in zip(("JLC", "CN"), shops):
        if price is None:
            line += f"{shop}: no price            "
            continue
        less = price[1] * (1 - FACTOR[then] / FACTOR[now])
        line += f"{shop}: {price[0]:7.2f} -> {price[0] - less:7.2f}, {less:6.2f} less   "
        for key in ("all", "hangs on the faces" if hangs else "does not"):
            old = total.setdefault((shop, key), [0, 0])
            old[0] += price[0]
            old[1] += less
    print(line)
for (shop, key), (price, less) in total.items():
    print(f"{shop}, {key}: {price:.2f}, {less:.2f} less" + (f" = US$ {less / YUAN:.0f} of {price / YUAN:.0f}" if shop == "CN" else ""))
