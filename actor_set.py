"""Actor photo set for Soul ID training (30 Nov, hard rule): ~25 real-looking photos per recurring actor from his approved
locked face, varied angle, expression, light and framing, same identity, same age, real unretouched skin.
Usage: actor_set.py <name> <locked_face> "<look>"  -> products/swat/actors/soul/<name>/NN.png"""
import sys, os, concurrent.futures as cf
sys.path.insert(0, '.')
import render
name, ref, look = sys.argv[1], sys.argv[2], sys.argv[3]
O = f'products/swat/actors/soul/{name}/'; os.makedirs(O, exist_ok=True)
ANG = ['facing the camera', 'three-quarter view turned left', 'three-quarter view turned right', 'profile facing left', 'profile facing right',
       'slightly from below', 'slightly from above']
EXP = ['neutral relaxed face', 'small closed-lip smile', 'open laugh', 'talking mid-sentence', 'slight frown, listening', 'surprised, eyebrows raised a little',
       'thoughtful, looking down']
LIGHT = ['soft overcast daylight on a city street', 'window light indoors in a cafe', 'golden late afternoon sun', 'bright open shade']
FRAME = ['head and shoulders portrait', 'close-up of the face', 'waist-up shot']
shots = []
for i in range(25):
    shots.append((i, ANG[i % len(ANG)], EXP[(i * 3) % len(EXP)], LIGHT[(i * 5) % len(LIGHT)], FRAME[i % len(FRAME)]))
def one(s):
    i, a, e, l, f = s
    p = (f'New candid photo of exactly the same man as image 1: same face, same identity, same age, same hair, same beard or stubble. {look} '
         f'{f}, {a}, {e}, {l}. Shot on a full-frame camera, 50mm, natural color. Real unretouched skin with visible pores, fine lines and '
         f'individual stubble hairs, no smoothing, no makeup, no freckle speckles. Plain background with no readable text, logos or watermarks. Only this one man in the photo.')
    try: return i, render.gen(p, [ref], f'{O}{i:02d}.png', allow=('people', 'person'))
    except Exception as ex: return i, f'FAIL {ex}'
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, shots): print(*r, flush=True)
