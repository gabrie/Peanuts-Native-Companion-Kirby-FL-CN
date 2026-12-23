import pathlib
p = pathlib.Path('/opt/peanuts-work/kirby-game/src-cn/native/modules/kirby_font.cpp')
s = p.read_text()
a = """std::optional<Raster> Draw(const GlyphSource& src, std::uint32_t cp) {
    for (const auto& face : src.faces) {"""
b = """std::optional<Raster> Draw(const GlyphSource& src, std::uint32_t cp) {
    std::optional<Raster> blank; // first blank glyph (advance only), if no face inks it
    for (const auto& face : src.faces) {"""
assert a in s; s = s.replace(a, b)
a2 = """        r.y0 -= static_cast<int>(std::lround(src.shift));
        stbtt_FreeShape(&font, verts);
        return r;
    }
    return std::nullopt;
}"""
b2 = """        r.y0 -= static_cast<int>(std::lround(src.shift));
        stbtt_FreeShape(&font, verts);
        // A face may claim a codepoint it cannot ink (the Japanese face and simplified
        // Chinese): keep its advance as a fallback and let later faces try.
        if (r.w == 0 || r.h == 0) {
            if (!blank)
                blank = r;
            continue;
        }
        return r;
    }
    return blank;
}"""
assert a2 in s; s = s.replace(a2, b2)
p.write_text(s)
print('patched')
