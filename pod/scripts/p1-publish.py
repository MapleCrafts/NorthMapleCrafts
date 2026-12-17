#!/usr/bin/env python3
"""Batch P1: `mockups` saves the default mockup of each created product to p1-mock/ (read-only);
`publish` pushes each product in p1-created.json to the connected Etsy shop (Alex approved the 13 on 2026-12-17)."""
import json, os, sys, ssl, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__))
TOKEN = open(os.path.join(HERE, 'token.txt')).read().strip()
SHOP = 30140852
def ctx():
    try:
        import certifi; return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        c = ssl.create_default_context()
        if os.path.exists('/etc/ssl/cert.pem'): c.load_verify_locations('/etc/ssl/cert.pem')
        return c
def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request('https://api.printify.com/v1' + path, data=data, method=method, headers={
        'Authorization': 'Bearer ' + TOKEN, 'User-Agent': 'NorthMapleCrafts', 'Content-Type': 'application/json'})
    try:
        return json.loads(urllib.request.urlopen(r, context=ctx(), timeout=300).read() or b'{}')
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'HTTP {e.code} {path}: {e.read().decode()[:1000]}')
done = json.load(open(os.path.join(HERE, 'p1-created.json')))
mode = sys.argv[1]
os.makedirs(os.path.join(HERE, 'p1-mock'), exist_ok=True)
for key, d in done.items():
    try:
        if mode == 'mockups':
            p = call('GET', f"/shops/{SHOP}/products/{d['id']}.json")
            imgs = [i for i in p['images'] if i.get('is_default')] or p['images']
            for n, im in enumerate(imgs[:1] + [i for i in p['images'] if i.get('position') == 'front'][1:2]):
                req = urllib.request.Request(im['src'], headers={'User-Agent': 'NorthMapleCrafts'})
                open(os.path.join(HERE, 'p1-mock', f'{key}-{n}.jpg'), 'wb').write(urllib.request.urlopen(req, context=ctx(), timeout=120).read())
            print('mock', key, len(p['images']), 'images')
        elif mode == 'publish':
            call('POST', f"/shops/{SHOP}/products/{d['id']}/publish.json", {'title': True, 'description': True, 'images': True, 'variants': True, 'tags': True, 'keyFeatures': True, 'shipping_template': True})
            print('publish requested', key)
        elif mode == 'status':
            p = call('GET', f"/shops/{SHOP}/products/{d['id']}.json")
            print(key, p.get('external'), p.get('is_locked'))
    except Exception as e:
        print('FAIL', key, e)
