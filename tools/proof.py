#!/usr/bin/env python3
"""tools/proof.py <nn-name> <on.png>   Files a pair made by tools/shot.sh (pair=N) as docs/graphics/<nn-name>-on.jpg and -off.jpg, plus -detail.jpg: the 640x360 part that changes most, off left, on right."""
import sys, os; import numpy as np; from PIL import Image
n, on = sys.argv[1:3]; a, b = Image.open(on).convert("RGB"), Image.open(on.replace(".png", "-off.png")).convert("RGB"); d = "docs/graphics"; os.makedirs(d, exist_ok=True)
x = np.abs(np.asarray(a, np.float32) - np.asarray(b, np.float32)).mean(2); s = np.pad(x.cumsum(0).cumsum(1), ((1, 0), (1, 0))); w, h = 640, 360
m = s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]; y0, x0 = np.unravel_index(m.argmax(), m.shape); box = (x0, y0, x0 + w, y0 + h)
a.save(f"{d}/{n}-on.jpg", quality=90, subsampling=0); b.save(f"{d}/{n}-off.jpg", quality=90, subsampling=0)
o = Image.new("RGB", (w * 2 + 8, h), "white"); o.paste(b.crop(box), (0, 0)); o.paste(a.crop(box), (w + 8, 0)); o.save(f"{d}/{n}-detail.jpg", quality=92, subsampling=0)
print(f"{n}: mean change {x.mean():.1f}, in the detail {m.max() / w / h:.1f} of 255 at {box}")
