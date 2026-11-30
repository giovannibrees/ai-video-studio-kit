"""Match chained takes at the join: measure the affine step between the outgoing last frame and the incoming first frame
(background features, LK flow, RANSAC), then warp the incoming take by its inverse so the join has no hop.
ease=1 lets the correction fade to identity over the take, which reads as the camera continuing its slow pull-back.
Usage: match_joins.py out_last_frame.png in.mp4 out.mp4 [ease] [prior_matrix.npy]   (writes out.mp4.npy = applied start matrix)"""
import sys, subprocess, cv2, numpy as np
ref, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
ease = len(sys.argv) > 4 and sys.argv[4] == '1'
a = cv2.imread(ref); cap = cv2.VideoCapture(src); fps = cap.get(5); W, H = int(cap.get(3)), int(cap.get(4))
frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
ga, gb = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)
mask = np.full(ga.shape, 255, np.uint8); mask[int(H*0.2):, int(W*0.13):int(W*0.83)] = 0  # background only: the walking leads fill the lower middle
p = cv2.goodFeaturesToTrack(ga, 800, 0.01, 8, mask=mask); q, st, _ = cv2.calcOpticalFlowPyrLK(ga, gb, p, None)
M, _ = cv2.estimateAffinePartial2D(p[st == 1], q[st == 1], method=cv2.RANSAC)
C = cv2.invertAffineTransform(M)
s = np.hypot(C[0, 0], C[1, 0]); print('correction scale', round(s, 4), 'shift', C[:, 2].round(1))
I = np.float32([[1, 0, 0], [0, 1, 0]]); n = len(frames)
p2 = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                       '-i', src, '-map', '0:v', '-map', '1:a?', '-c:a', 'copy', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    k = (1 - i / (n - 1)) if ease else 1.0
    k = k * k * (3 - 2 * k) if ease else k
    T = (I + (C - I) * k).astype(np.float32)
    p2.stdin.write(cv2.warpAffine(f, T, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT).tobytes())
p2.stdin.close(); p2.wait(); print(dst)
