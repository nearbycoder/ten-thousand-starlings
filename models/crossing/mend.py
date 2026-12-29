#!/usr/bin/env python3
"""mend.py [--write] card... : fills hairline cracks in a card's alpha. Cards traced on the processor lose cover where two things
meet inside the picture (mortar, a seam, a hat against hair). A crack is filled only when it is thin and solid picture lies all
round it, so rigging, fringes and leaves keep their gaps. Prints the share of the card that was cracked."""
import os, sys
import numpy as np, cv2
C = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "unity/Assets/Resources/Cards/")
def mend(n, write):
    p = C + n + "_col.png"; q = cv2.imread(p, -1)
    if q is None or q.ndim < 3 or q.shape[2] < 4: return 0.
    a = q[..., 3].astype(np.float32) / 255; o = a.copy()
    for it in range(3):
        c = cv2.morphologyEx(a, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))); m = cv2.blur((a > .42).astype(np.float32), (17, 17)); w = np.clip((m - .66) / .10, 0, 1); a = np.maximum(a, c * w)
    s = float(((a > .42) & (o <= .42)).sum() / max((o > .42).sum(), 1))
    if write and s > 0: q[..., 3] = np.round(a * 255).astype(np.uint8); cv2.imwrite(p, q)
    return s
if __name__ == "__main__":
    for n in [q for q in sys.argv[1:] if q[0] != "-"]: print(f"{mend(n, '--write' in sys.argv):.4f} {n}")
