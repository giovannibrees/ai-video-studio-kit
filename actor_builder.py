"""Actor builder (Giovanni, 30 Nov: "SAVE THIS AS A TOOL"). One tool for PROCESS.md step 2: a fixed, human-looking actor.
  python3 actor_builder.py set <name> <locked_face> "<look>"      # ~25 photos from the approved face (angles, expressions, light, framing)
  python3 actor_builder.py scout <name> <locked_face> <url|video|frame> [...]   # ~10 photos on REAL phone-shot bases (ref_scout):
                                                                   # light, grain, lens and pose from a real clip, face = the actor;
                                                                   # face check: result must match the actor, not the source person
  python3 actor_builder.py sheet <name>                           # contact sheet for review (reviewer agent, then Giovanni)
  python3 actor_builder.py train <name>                           # prints the Soul ID training steps and the photo list for upload
Photos: products/<product>/actors/soul/<name>/ (gitignored). Search of social clips needs SCRAPECREATORS_API_KEY; without it, pass URLs.
After his OK on the sheet: train a Higgsfield Soul ID (soul_train_wizard), save it as an Element, record the id in assets/higgsfield-ids.md.
"""
import sys, os, glob, subprocess, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.environ.get('ACTOR_ROOT', 'products/swat/actors/soul')
def d(name): p = os.path.join(ROOT, name); os.makedirs(p, exist_ok=True); return p
def cmd_set(name, face, look):
    subprocess.run([sys.executable, 'films/swat/actor_set.py', name, face, look], check=True)
def cmd_scout(name, face, srcs):
    import render, cv2
    frames = []
    for s in srcs:
        if s.startswith('http'):
            subprocess.run([sys.executable, 'ref_scout.py', 'fetch', s], check=True); continue
        if s.lower().endswith(('.mp4', '.mov', '.webm')):
            subprocess.run([sys.executable, 'ref_scout.py', 'frames', s, '--n', '4'], check=True); continue
        frames.append(s)
    if not frames: frames = sorted(glob.glob('refs/scout/frames/*.jpg'))[:10]
    out = d(name); n0 = len(glob.glob(out + '/scout_*.jpg'))
    P = ('Replace only the person in image 1 with exactly the man in image 2: his face, identity, age, hair and beard or stubble. '
         'Keep image 1 exactly: the light, grain, lens, camera angle, pose, clothes style, room or street. A real phone photo, '
         'real unretouched skin with pores and fine lines, no smoothing, no freckle speckles. No readable text, logos or watermarks. Only this one man.')
    def one(i_f):
        i, f = i_f
        try: return f, render.gen(P, [f, face], f'{out}/scout_{n0 + i:02d}.png', allow=('people', 'person'))
        except Exception as e: return f, f'FAIL {e}'
    with cf.ThreadPoolExecutor(3) as ex:
        for r in ex.map(one, enumerate(frames)): print(*r, flush=True)
def cmd_sheet(name):
    from PIL import Image
    fs = sorted(glob.glob(os.path.join(ROOT, name, '*.jpg')) + glob.glob(os.path.join(ROOT, name, '*.png')))
    cols = 6; w = 320; h = 180; rows = (len(fs) + cols - 1) // cols
    s = Image.new('RGB', (cols * w, rows * h), 'white')
    for i, f in enumerate(fs):
        im = Image.open(f).convert('RGB'); im.thumbnail((w, h)); s.paste(im, ((i % cols) * w + (w - im.width) // 2, (i // cols) * h + (h - im.height) // 2))
    out = os.path.join(ROOT, f'{name}_sheet.jpg'); s.save(out, quality=88); print(out, len(fs), 'photos')
def cmd_train(name):
    fs = sorted(glob.glob(os.path.join(ROOT, name, '*.jpg')) + glob.glob(os.path.join(ROOT, name, '*.png')))
    print(f'{len(fs)} photos for {name}. Only after Giovanni approved the sheet: open Higgsfield soul_train_wizard, upload these,')
    print('train (about 25 credits), save as an Element, then record the Soul ID and Element id in assets/higgsfield-ids.md.')
    for f in fs: print(' ', f)
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    {'set': lambda: cmd_set(a[1], a[2], a[3]), 'scout': lambda: cmd_scout(a[1], a[2], a[3:]), 'sheet': lambda: cmd_sheet(a[1]),
     'train': lambda: cmd_train(a[1])}[a[0]]()
