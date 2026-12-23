import pathlib
root = pathlib.Path('/opt/peanuts-work/kirby-game/src-cn/native/modules')

def sub(fn, pairs):
    p = root/fn; s = p.read_text(); orig = s
    for a,b in pairs:
        assert a in s, (fn,a)
        s = s.replace(a,b)
    if s != orig:
        p.write_text(s); print(fn,'patched')

# 1. text tables -> official Simplified Chinese
sub('kfl_data.h', [('"US_English"', '"CN_Chinese"')])

# 2. hardcoded UI strings
sub('kfl_view.cpp', [
    ('"Clear the stage"', '"通过关卡"'),
    ('"PLAYING NOW"', '"正在游玩"'),
    ('"LAST PLAYED"', '"上次游玩"'),
])

# 3. module glue: CHI font region, non-standard atlas, diag prefixes
sub('01004D300C5AE000.cpp', [
    ('''    explicit Module(const EdenDsmodHostApi& host) : romfs{MakeRomfsReader(host)} {''',
     '''    explicit Module(const EdenDsmodHostApi& host) : romfs{MakeRomfsReader(host)} {
        KirbyFont::SetRegion("CN_Chinese"); // Chinese text tables, CHI font combination'''),
    ('KirbyFont::BuildFontAtlas(romfs, logical.substr(5), true)',
     'KirbyFont::BuildFontAtlas(romfs, logical.substr(5), false)'),
    ('KirbyFont::BuildFontAtlas(romfs, *spec, true)',
     'KirbyFont::BuildFontAtlas(romfs, *spec, false)'),
    ('"Live check: "', '"实时检查："'),
    ('"  bad "', '"  坏页 "'),
    ('mods_line = "Mods "', 'mods_line = "模块 "'),
    ('"Kirby and the Forgotten Land DSMod"', '"星之卡比 探索发现下屏插件"'),
])

# 4. font atlas: rasterise every codepoint the Chinese tables + manifest/UI use
extra_literal = (
    "星之卡比探索发现下屏插件小镇当前收藏关卡已拯救的瓦豆鲁迪小镇等级设施街角演奏"
    "咖啡店消费读取存档后开始最佳本隐藏任务尚未选择在世界地图后会显示在这里"
    "硬币稀有石复制能力进化点按查看详情模型宝藏之路设计图返回尚未获得攻击力连射力"
    "正在游玩上次通过实时检查坏页模块世界"
)
font_patch = '''
    // Chinese build: also rasterise every codepoint the official Simplified Chinese text
    // tables (the ones kfl_data reads) and the manifest/hardcoded UI use, so the host atlas
    // covers all dynamic Chinese text. The glyph table extends to the highest such codepoint.
    std::set<std::uint32_t> extra;
    {
        static const char kUi[] =
            "EXTRA_LITERAL";
        for (std::size_t i = 0; kUi[i];) {
            std::uint32_t cp = static_cast<unsigned char>(kUi[i++]);
            if (cp >= 0xC0) {
                const int n = cp < 0xE0 ? 1 : cp < 0xF0 ? 2 : 3;
                cp &= (1u << (6 - n)) - 1;
                for (int k = 0; k < n; ++k)
                    cp = (cp << 6) | (static_cast<unsigned char>(kUi[i++]) & 63);
            }
            if (cp > LastCodepoint)
                extra.insert(cp);
        }
        static const char* kTables[] = {
            "/msg/Kirby15/CN_Chinese/Mission.msbt", "/msg/Kirby15/CN_Chinese/Town.msbt",
            "/msg/Kirby15/CN_Chinese/AbilityList.msbt", "/msg/Kirby15/CN_Chinese/Name/StageName.msbt",
            "/msg/Kirby15/CN_Chinese/Name/AreaName.msbt", "/msg/Kirby15/CN_Chinese/Name/AbilityName.msbt",
            "/msg/Kirby15/CN_Chinese/Name/FigureName.msbt", "/msg/Kirby15/CN_Chinese/Name/CstageName.msbt",
        };
        for (const char* path : kTables) {
            const auto msbt = read(path);
            if (!msbt)
                continue;
            for (const auto& label : KirbyAssets::MsbtLabels(*msbt))
                if (const auto text = KirbyAssets::MsbtText(*msbt, label))
                    for (const char32_t c : *text)
                        if (c > LastCodepoint && c < 0x10000)
                            extra.insert(static_cast<std::uint32_t>(c));
        }
    }
    const std::uint32_t last_cp = extra.empty() ? LastCodepoint : std::max(LastCodepoint, *extra.rbegin());

    // Rasterise every rendered codepoint the fonts have, in codepoint order.
'''.replace('EXTRA_LITERAL', extra_literal)

sub('kirby_font.cpp', [
    ('#include <mutex>', '#include <mutex>\n#include <set>'),
    ('''    // Rasterise every rendered codepoint the fonts have, in codepoint order.
''', font_patch),
    ('''    for (std::uint32_t cp = FirstCodepoint; cp <= LastCodepoint; ++cp) {
        if (!Rendered(cp))
            continue;''',
     '''    for (std::uint32_t cp = FirstCodepoint; cp <= last_cp; ++cp) {
        if (!Rendered(cp) && !extra.count(cp))
            continue;'''),
    ('out->glyphs.resize(LastCodepoint - FirstCodepoint + 1, blank);',
     'out->glyphs.resize(last_cp - FirstCodepoint + 1, blank);'),
    ('''    for (std::uint32_t cp = FirstCodepoint; cp <= LastCodepoint; ++cp) {
        auto& slot = out->glyphs[cp - FirstCodepoint];''',
     '''    for (std::uint32_t cp = FirstCodepoint; cp <= last_cp; ++cp) {
        auto& slot = out->glyphs[cp - FirstCodepoint];'''),
])
print('done')
