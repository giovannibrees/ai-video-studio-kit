"""Restore a chained out-frame before the next take (rule 30 Nov: chaining loses detail).
Extract the frame at t, upscale 2x, face-standard pass on each face (SOFTEN + restore with the locked face),
remove freckle speckles on Alex, write <out>.png (full size) and <out>.jpg (1920 wide for upload).
Usage: restore_out.py in.mp4 t out_prefix samX,samY alexX,alexY   (face centres in 1080p pixels)"""
import sys, os, subprocess, cv2, numpy as np
sys.path.insert(0, '.')
src, t, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
sam = [int(v) * 2 for v in sys.argv[4].split(',')]; alex = [int(v) * 2 for v in sys.argv[5].split(',')]
raw = out + '_raw.png'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', 'scale=3840:2160:flags=lanczos', raw], check=True)
F = ("Restore this exact soft photo crop as a sharp real photograph taken with a 50mm lens: same composition, same pose, same head angle, "
     "same mouth shape, same expression and eyeline, nothing added, removed or moved, do not rotate the head toward the camera and do not change the expression. {} has the facial identity of image 2 only: real unretouched skin with visible pores "
     "and fine lines and short stubble hairs, only the few small marks that image 2 has, no added dots or spots, same age. Everything else stays as it is. "
     "Natural color, fine film grain.")
env = dict(os.environ, SOFTEN='2.0', CROP='2')  # 2.6 let the model replace the head with the reference photo (30 Nov)
s1 = out + '_s.png'
subprocess.run(['python3', 'products/swat/film/patch_edit.py', raw, s1, str(sam[0]), str(sam[1]), F.format('The bearded man'),
                'products/swat/filmA/frames/S09b_face.png'], check=True, env=env)
s2 = out + '_f.png'
subprocess.run(['python3', 'products/swat/film/patch_edit.py', s1, s2, str(alex[0]), str(alex[1]), F.format('The man in the white shirt'),
                'products/swat/filmB/frames/ref_alex_skin_ok.jpg'], check=True, env=env)
im = cv2.imread(s2); x0, y0, x1, y1 = alex[0] - 440, alex[1] - 520, alex[0] + 440, alex[1] + 600
roi = im[y0:y1, x0:x1].copy(); lab = cv2.cvtColor(roi, cv2.COLOR_BGR2LAB).astype(np.float32)
L, A = lab[..., 0], lab[..., 1]
bgL = cv2.medianBlur(L.astype(np.uint8), 15).astype(np.float32); bgA = cv2.medianBlur(A.astype(np.uint8), 15).astype(np.float32)
skin = cv2.erode((cv2.inRange(cv2.cvtColor(roi, cv2.COLOR_BGR2HSV), (0, 30, 70), (25, 200, 255)) > 0).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
m = (((bgL - L) > 10) & ((A - bgA) > 2) & skin).astype(np.uint8)
n, lbl, st, _ = cv2.connectedComponentsWithStats(m)
keep = sorted([i for i in range(1, n) if 3 <= st[i, 4] <= 120], key=lambda i: -st[i, 4])
mask = cv2.dilate(np.isin(lbl, keep[4:]).astype(np.uint8) * 255, np.ones((3, 3), np.uint8))
im[y0:y1, x0:x1] = cv2.inpaint(roi, mask, 3, cv2.INPAINT_TELEA)
cv2.imwrite(out + '.png', im); cv2.imwrite(out + '.jpg', cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 95])
print(out, 'speckles removed', max(0, len(keep) - 4))
