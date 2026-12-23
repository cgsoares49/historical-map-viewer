"""Georeference the Wikipedia 'Atintanians - location according to modern historians' map (960x964) by its city dots; report residuals."""
import numpy as np, json, math
CP = {  # name: (pixel x, y as read from the image, lon, lat)
 "Epidamnus": (140, 114, 19.4514, 41.3231), "Apollonia": (147, 375, 19.4733, 40.7189), "Orikos": (130, 551, 19.4317, 40.3361), "Butrint": (337, 805, 20.0214, 39.7456),
 "Phoenice": (346, 729, 20.0588, 39.9134), "Berat": (309, 380, 19.9522, 40.7058), "Lychnidus": (601, 198, 20.8010, 41.1172), "Gorice(Korce)": (660, 398, 20.7808, 40.6186),
 "Heraclea L.": (793, 247, 21.3394, 41.0033), "Antigonea": (406, 652, 20.16, 40.01), "Byllis": (233, 456, 19.7311, 40.5456), "Himare": (239, 648, 19.7436, 40.1013), "Zgerdhesh": (252, 43, 19.7858, 41.4975)}
P = np.array([[v[0], v[1]] for v in CP.values()], float); LL = np.array([[v[2], v[3]] for v in CP.values()], float)
A = np.c_[P, np.ones(len(P))]
cx, *_ = np.linalg.lstsq(A, LL[:, 0], rcond=None); cy, *_ = np.linalg.lstsq(A, LL[:, 1], rcond=None)
pred = np.c_[A @ cx, A @ cy]; KX = 111.32 * math.cos(math.radians(40.5)); KY = 110.57
res = np.hypot((pred[:, 0] - LL[:, 0]) * KX, (pred[:, 1] - LL[:, 1]) * KY)
for n, r in zip(CP, res): print("%-14s residual %.1f km" % (n, r))
print("median %.1f km, max %.1f km; lon = %.5f*x + %.5f*y + %.4f ; lat = %.5f*x + %.5f*y + %.4f" % (np.median(res), res.max(), cx[0], cx[1], cx[2], cy[0], cy[1], cy[2]))
json.dump({"cx": cx.tolist(), "cy": cy.tolist(), "median_km": float(np.median(res))}, open("teuta230_artmap_fit.json", "w"))
