import pathlib
p = pathlib.Path('/opt/peanuts-work/kirby-game/src-cn/native/modules/kirby_font.cpp')
s = p.read_text()
# remove debug prints
s = s.replace("""            std::fprintf(stderr, "face %s ranges", name.c_str());
            for (auto& r : ranges) std::fprintf(stderr, " %X-%X", r.first, r.second);
            std::fprintf(stderr, "\\n");
""", "")
s = s.replace("""            std::fprintf(stderr, "  file %zu\\n", face.file ? face.file->size() : 0);
""", "")
a = """    std::optional<std::vector<std::uint8_t>> bin;
    for (const std::string& r : {region, std::string{"STD"}})
        if ((bin = read("/font/Region/" + r + "/" + member + "-Scalable.bin")))
            break;"""
b = """    std::optional<std::vector<std::uint8_t>> bin;
    // Forgotten Land names the combination <member>.bin, Return to Dream Land <member>-Scalable.bin
    for (const std::string& r : {region, std::string{"STD"}}) {
        if ((bin = read("/font/Region/" + r + "/" + member + "-Scalable.bin")) ||
            (bin = read("/font/Region/" + r + "/" + member + ".bin")))
            break;
    }"""
assert a in s
s = s.replace(a, b)
p.write_text(s)
print('patched')
