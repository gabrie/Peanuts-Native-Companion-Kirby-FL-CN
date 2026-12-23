import zipfile, json, hashlib, pathlib

SRC = pathlib.Path(__file__).parent / 'official-1.0.0.dsmod.zip'
OUT = pathlib.Path(__file__).parent / '01004D300C5AE000-KirbyAndTheForgottenLand-1.0.1.dsmod.zip'
SX = 1280 / 1240
SY = 960 / 1080

def rx(v): return int(round(v * SX))
def ry(v): return int(round(v * SY))

def walk(o):
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if k in ('rect', 'box') and isinstance(v, list) and len(v) == 4:
                o[k] = [rx(v[0]), ry(v[1]), rx(v[2]), ry(v[3])]
            elif k == 'pivot' and isinstance(v, list) and len(v) == 2:
                o[k] = [rx(v[0]), ry(v[1])]
            elif k in ('wrap_width', 'repeat_dx') and isinstance(v, (int, float)):
                o[k] = rx(v)
            elif k in ('repeat_dy', 'repeat_row_dy', 'row_h') and isinstance(v, (int, float)):
                o[k] = ry(v)
            elif k == 'src' and isinstance(v, str):
                o[k] = v.replace('gen/sky/1240/1080', 'gen/sky/1280/960')
            else:
                walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)

zin = zipfile.ZipFile(SRC)
manifest = json.loads(zin.read('dualscreen/manifest.json'))
manifest['canvas_w'] = 1280
manifest['canvas_h'] = 960
manifest['preload'] = [p.replace('gen/sky/1240/1080', 'gen/sky/1280/960') for p in manifest['preload']]
walk(manifest)
manifest_raw = (json.dumps(manifest, ensure_ascii=False, separators=(',', ':')) + '\n').encode()

package = json.loads(zin.read('package.json'))
package['version'] = '1.0.1'
package_raw = (json.dumps(package, ensure_ascii=False, indent=1) + '\n').encode()

with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == 'dualscreen/manifest.json':
            data = manifest_raw
        elif item.filename == 'package.json':
            data = package_raw
        zout.writestr(item.filename, data)

print(OUT.name, OUT.stat().st_size, hashlib.sha256(OUT.read_bytes()).hexdigest())
# verify
z = zipfile.ZipFile(OUT)
m = json.loads(z.read('dualscreen/manifest.json'))
p = json.loads(z.read('package.json'))
print('canvas', m['canvas_w'], m['canvas_h'], 'version', p['version'])
print('build_ids', m['module']['build_ids'])
for plat, lib in m['module']['libraries'].items():
    data = z.read('dualscreen/' + lib['path'])
    print(plat, len(data), hashlib.sha256(data).hexdigest(), 'pin_ok', hashlib.sha256(data).hexdigest() == lib['sha256'])
rects = []
def collect(o):
    if isinstance(o, dict):
        if 'rect' in o and isinstance(o['rect'], list): rects.append(o['rect'])
        for v in o.values(): collect(v)
    elif isinstance(o, list):
        for v in o: collect(v)
collect(m)
print('rects', len(rects), 'x', min(r[0] for r in rects), max(r[0]+r[2] for r in rects),
      'y', min(r[1] for r in rects), max(r[1]+r[3] for r in rects))
print('manifest compact', b'\n' not in z.read('dualscreen/manifest.json').strip())
