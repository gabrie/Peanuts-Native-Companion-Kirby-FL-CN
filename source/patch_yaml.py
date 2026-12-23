import pathlib, re
p = pathlib.Path('/opt/peanuts-work/kirby-game/src-cn/native/modules/kirby_assets.cpp')
s = p.read_text()
s = s.replace("std::optional<YamlNode> YamlAt(std::span<const u8> s, u64 at, int depth) {",
              "std::optional<YamlNode> YamlAt(std::span<const u8> s, u64 at, int depth, bool absolute = false) {")
s = s.replace("""        const auto to = static_cast<std::int64_t>(field) + static_cast<std::int32_t>(U32(s, field));""",
              """        const auto to = absolute ? static_cast<std::int64_t>(U32(s, field))
                                 : static_cast<std::int64_t>(field) + static_cast<std::int32_t>(U32(s, field));""")
s = s.replace("auto value = to ? YamlAt(s, *to, depth + 1) : std::nullopt;",
              "auto value = to ? YamlAt(s, *to, depth + 1, absolute) : std::nullopt;")
s = s.replace("""    return YamlAt(s, 0x1C, 0);""",
              """    return YamlAt(s, 0x1C, 0, s.size() > 6 && s[6] == 4); // XBIN4: absolute offsets (Forgotten Land)""")
p.write_text(s)
print('patched', s.count('absolute'))
# remove debug prints in kirby_font.cpp
q = pathlib.Path('/opt/peanuts-work/kirby-game/src-cn/native/modules/kirby_font.cpp')
t = q.read_text()
t = re.sub(r'    std::fprintf\(stderr, "combo region.*?defines != nullptr\);\n', '', t, flags=re.S)
t = re.sub(r'    if \(doc\) for \(auto& kv : doc->map\).*?\n', '', t)
t = t.replace("""            std::fprintf(stderr, "face %s ranges", name.c_str());
            for (auto& r : ranges) std::fprintf(stderr, " %X-%X", r.first, r.second);
            std::fprintf(stderr, "\\n");
""", "")
t = t.replace("""            std::fprintf(stderr, "  file %zu\\n", face.file ? face.file->size() : 0);
""", "")
q.write_text(t)
print('debug removed', 'fprintf' in t)
