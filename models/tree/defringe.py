"""Takes the white out of thin tips: where a card's edge picked up the empty sky, borrow the colour of the nearest solid paint.
Use: python defringe.py card_col.png [more ...]   Safe to run twice."""
import sys, cv2, numpy as np
for f in sys.argv[1:]:
    im = cv2.imread(f, -1); a = im[..., 3]; c = im[..., :3].astype(np.float32); lum = c.mean(2); sat = c.max(2) - c.min(2)
    # local colour of the solid paint only, weighted by alpha and by being neither pale nor grey
    good = ((a > 200) & ~((lum > 165) & (sat < 45))).astype(np.float32)
    k = (31, 31); w = cv2.GaussianBlur(good, k, 6) + 1e-5; near = cv2.GaussianBlur(c * good[..., None], k, 6) / w[..., None]
    pale = np.clip((lum - near.mean(2) - 38) / 30, 0, 1) * (sat < 60) * (w > 2e-4)
    edge = cv2.erode((a > 128).astype(np.uint8), np.ones((9, 9), np.uint8)) == 0
    q = (pale * edge)[..., None]; im[..., :3] = np.clip(c * (1 - q) + near * q, 0, 255).astype(np.uint8); cv2.imwrite(f, im, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    print(f, 'fixed', int((q > 0.5).sum()), 'pixels')
