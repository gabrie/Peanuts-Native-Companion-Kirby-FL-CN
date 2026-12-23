import zipfile, json, hashlib, pathlib, subprocess, sys

base = pathlib.Path(__file__).parent
src_zip = base / '01004D300C5AE000-KirbyAndTheForgottenLand-1.0.1.dsmod.zip'
out = base / '01004D300C5AE000-KirbyAndTheForgottenLand-1.0.4.dsmod.zip'
so_src = pathlib.Path(sys.argv[1])  # stripped android .so

TRANS = {
    'Kirby and the Forgotten Land': '星之卡比 探索发现',
    'Town': '小镇', 'TOWN': '小镇',
    'Now': '当前', 'NOW': '当前',
    'COLLECTION': '收藏', 'Collection': '收藏',
    'STAGES': '关卡', 'Stages': '关卡',
    'WADDLE DEES RESCUED': '已拯救的瓦豆鲁迪',
    'TOWN LEVEL': '小镇等级',
    'PLACES IN TOWN': '小镇设施',
    'WADDLE LIVE! LEVEL': '街角瓦豆演奏等级',
    'SPENT AT THE CAFE': '咖啡店消费',
    'Load a save file to begin': '读取存档后开始',
    'Best': '最佳',
    'WADDLE DEES IN THIS STAGE': '本关卡的瓦豆鲁迪',
    'HIDDEN': '隐藏',
    'MISSIONS': '任务',
    'No stage picked yet': '尚未选择关卡',
    'Pick a stage on the world map and it shows up here.': '在世界地图选择关卡后会显示在这里。',
    'World 1': '世界 1', 'World 2': '世界 2', 'World 3': '世界 3',
    'World 4': '世界 4', 'World 5': '世界 5', 'World 6': '世界 6',
    'STAR COINS': '硬币星',
    'RARE STONES': '稀有石',
    'COPY ABILITIES': '复制能力', 'Copy Abilities': '复制能力',
    'EVOLUTIONS': '进化',
    'TAP FOR DETAILS  >': '点按查看详情  >',
    'FIGURES': '模型', 'Figures': '模型',
    'TREASURE ROADS': '宝藏之路', 'Treasure Roads': '宝藏之路',
    'BLUEPRINTS': '设计图',
    '< BACK': '< 返回',
    'Tap an ability': '点按能力',
    'POWER': '攻击力',
    'RAPID-FIRE': '连射力',
    'Not found yet': '尚未获得',
}

zin = zipfile.ZipFile(src_zip)
manifest = json.loads(zin.read('dualscreen/manifest.json'))
assert manifest['canvas_w'] == 1280 and manifest['canvas_h'] == 960

untranslated = set()
def walk(o):
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if k in ('text', 'label', 'title', 'subtitle', 'description') and isinstance(v, str) and v:
                if v in TRANS:
                    o[k] = TRANS[v]
                elif any(c.isalpha() for c in v):
                    untranslated.add(v)
            else:
                walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
walk(manifest)
manifest['name'] = '星之卡比 探索发现下屏插件'
print('untranslated manifest texts:', untranslated)

so_data = so_src.read_bytes()
sha = hashlib.sha256(so_data).hexdigest()
manifest['module']['libraries']['android-arm64-v8a']['sha256'] = sha
manifest_raw = (json.dumps(manifest, ensure_ascii=False, separators=(',', ':')) + '\n').encode()

package = json.loads(zin.read('package.json'))
package['version'] = '1.0.4'
package['name'] = '星之卡比 探索发现下屏插件'
package['module']['libraries']['android-arm64-v8a']['sha256'] = sha
package_raw = (json.dumps(package, ensure_ascii=False, indent=1) + '\n').encode()

with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == 'dualscreen/manifest.json':
            data = manifest_raw
        elif item.filename == 'package.json':
            data = package_raw
        elif item.filename == 'dualscreen/modules/android-arm64-v8a/01004D300C5AE000.so':
            data = so_data
        zout.writestr(item.filename, data)

print(out.name, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest())
z = zipfile.ZipFile(out)
m = json.loads(z.read('dualscreen/manifest.json')); p = json.loads(z.read('package.json'))
print('canvas', m['canvas_w'], m['canvas_h'], 'version', p['version'], 'name', m['name'])
for plat, lib in m['module']['libraries'].items():
    data = z.read('dualscreen/' + lib['path'])
    print(plat, len(data), 'pin_ok', hashlib.sha256(data).hexdigest() == lib['sha256'])
print('manifest compact', b'\n' not in z.read('dualscreen/manifest.json').strip())
# scan player-visible english left in manifest texts
left = set()
def scan(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('text','label','title') and isinstance(v,str) and any('a'<=c.lower()<='z' for c in v):
                left.add(v)
            else:
                scan(v)
    elif isinstance(o, list):
        for v in o: scan(v)
scan(m)
print('english left in manifest texts:', left)
