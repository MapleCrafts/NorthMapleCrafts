#!/usr/bin/env python3
"""Make a silent ~10 s flip-through video for each P1 listing from its Printify mockups.
Usage (in printify/):  python3 p1-videos.py build   -> p1-videos/<key>.mp4 + p1-videos/map.json {etsy_listing_id: path}
Read-only toward Printify (GET product + download mockup images). Needs Pillow and ffmpeg (PATH or imageio-ffmpeg)."""
import json, os, sys, ssl, subprocess, shutil, io, urllib.request
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
TOKEN = open(os.path.join(HERE, 'token.txt')).read().strip()
SHOP = 30140852
OUT = os.path.join(HERE, 'p1-videos'); os.makedirs(OUT, exist_ok=True)
S, FPS, HOLD, TR = 1080, 24, 2.0, 0.4
ETSY = {'reading-season': 4642946548, 'one-more-chapter': 4642957549, 'dog-mom-club': 4642946684, 'plant-lady': 4642957673,
        'teaching-little-learners': 4642957809, 'mama-groovy': 4642957875, 'mrs-est-2027': 4642947024, 'cats-coffee-mug': 4642958017,
        'poster-1': 4642947166, 'poster-2': 4642958195, 'poster-3': 4642958263, 'calendar-2027': 4642947426, 'blanket-midcentury': 4642958487}
def ctx():
    try:
        import certifi; return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        c = ssl.create_default_context()
        if os.path.exists('/etc/ssl/cert.pem'): c.load_verify_locations('/etc/ssl/cert.pem')
        return c
def get(url, auth=True):
    h = {'User-Agent': 'NorthMapleCrafts'}
    if auth: h['Authorization'] = 'Bearer ' + TOKEN
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), context=ctx(), timeout=120).read()
def ffmpeg_bin():
    b = shutil.which('ffmpeg')
    if b: return b
    try:
        import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--user', '-q', 'imageio-ffmpeg'], check=True)
        import importlib, site; importlib.invalidate_caches(); sys.path.append(site.getusersitepackages())
        import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
def square(im):
    im = im.convert('RGB'); w, h = im.size; s = max(w, h)
    bg = Image.new('RGB', (s, s), im.getpixel((2, 2))); bg.paste(im, ((s - w) // 2, (s - h) // 2))
    return bg.resize((int(S * 1.08), int(S * 1.08)), Image.LANCZOS)
def pick(p, n=5):
    imgs = p['images']
    dv = [v['id'] for v in p['variants'] if v.get('is_enabled')]
    default = next((i for i in imgs if i.get('is_default')), imgs[0])
    base = set(default['variant_ids'])
    same = [i for i in imgs if base & set(i['variant_ids'])]
    out, seen = [], set()
    for i in [default] + same:
        if i['position'] in seen or i['src'] in [o['src'] for o in out]: continue
        seen.add(i['position']); out.append(i)
    # add other colours' front shots for apparel / sizes for others
    for i in imgs:
        if len(out) >= n: break
        if i['position'] == default['position'] and i['src'] not in [o['src'] for o in out]:
            out.append(i)
    return out[:n]
def frame(im, t):
    cw = max(S, int(im.width / (1.0 + 0.08 * t))); o = (im.width - cw) // 2
    return im.crop((o, o, o + cw, o + cw)).resize((S, S), Image.BILINEAR)
def video(key, ims, ff):
    path = os.path.join(OUT, key + '.mp4')
    p = subprocess.Popen([ff, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{S}x{S}', '-r', str(FPS), '-i', '-',
                          '-an', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    n = len(ims); hold = int(HOLD * FPS); tr = int(TR * FPS); total = hold + tr
    for i in range(n):
        for k in range(hold): p.stdin.write(frame(ims[i], k / total).tobytes())
        if i < n - 1:
            for k in range(tr):
                e = (k + 1) / tr; e = e * e * (3 - 2 * e); off = int(S * e)
                a = frame(ims[i], (hold + k) / total); b = frame(ims[i + 1], 0)
                c = Image.new('RGB', (S, S)); c.paste(a.crop((off, 0, S, S)), (0, 0)); c.paste(b.crop((0, 0, off, S)), (S - off, 0))
                p.stdin.write(c.tobytes())
    p.stdin.close(); p.wait()
    return path, n * HOLD + (n - 1) * TR
if __name__ == '__main__':
    done = json.load(open(os.path.join(HERE, 'p1-created.json')))
    ff = ffmpeg_bin(); m = {}
    only = sys.argv[2:]
    for key, d in done.items():
        if only and key not in only: continue
        try:
            p = json.loads(get(f"https://api.printify.com/v1/shops/{SHOP}/products/{d['id']}.json"))
            sel = pick(p)
            if len(sel) < 4:  # pad short sets with a slower hold on the default shot
                sel = (sel * 4)[:4]
            ims = [square(Image.open(io.BytesIO(get(i['src'], auth=False)))) for i in sel]
            path, secs = video(key, ims, ff)
            m[str(ETSY[key])] = path
            print('OK', key, len(sel), 'shots', f'{secs:.1f}s', path)
        except Exception as e:
            print('FAIL', key, e)
    json.dump(m, open(os.path.join(OUT, 'map.json'), 'w'), indent=1)
    print('videos:', len(m))
