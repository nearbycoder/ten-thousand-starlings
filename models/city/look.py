"""look.py out.jpg vh x,x,x [W]: the act as it stands, without Unity."""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../tools'); import cards as T, numpy as np, cv2
d = json.load(open(T.ACTS + '/city.json')); d['lamps'] = []; p = T.ACTS + '/_cityprev.json'; json.dump(d, open(p, 'w')); T.LOOK['_cityprev'] = T.LOOK['city']; W = int(sys.argv[4]) if len(sys.argv) > 4 else 1440
try: r = [T.compose('_cityprev', float(v), float(x), W, W * 9 // 16) for v in sys.argv[2].split(',') for x in sys.argv[3].split(',')]
finally: os.remove(p)
cv2.imwrite(sys.argv[1], (np.clip(np.concatenate(r, 0)[..., ::-1], 0, 1) * 255).astype(np.uint8))
