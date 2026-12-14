# SMP-CO logo: SMP header and bottom word as SMP-GR (all banks), big "co".
import json, re, sys, zlib, struct
src = open(sys.argv[1], encoding="utf-8").read()
gr = re.search(r'"SMP-GR": \[(.*?)\]', src, re.S).group(1)
G = [[int(c) for c in r] for r in re.findall(r'"([01]{32})"', gr)]
for r in range(6, 18):
    G[r] = [0] * 32
def fill(r0, r1, c0, c1):
    for r in range(r0, r1 + 1):
        for c in range(c0, c1 + 1): G[r][c] = 1
fill(6, 8, 2, 14); fill(9, 14, 2, 6); fill(15, 17, 2, 14)          # c
fill(6, 8, 17, 29); fill(9, 14, 17, 21); fill(9, 14, 25, 29); fill(15, 17, 17, 29)  # o
out = sys.argv[2]
open(out + "/rom_e12_copy.pbm", "w", newline="\n").write("P1\n32 24\n" + "".join(" ".join(map(str, row)) + "\n" for row in G))
def png(path, w, h, ct, rows):
    raw = b"".join(b"\0" + bytes(r) for r in rows)
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw, 9)) + ch(b"IEND", b""))
png(out + "/SMP-CO_logo.png", 32, 24, 6, [sum(([0, 0, 0, 255] if v else [255, 255, 255, 255] for v in row), []) for row in G])
web = []
for row in G:
    web += [sum((([0, 0, 0] if v else [205, 40, 36]) * 6 for v in row), [])] * 6
png(out + "/SMP-CO_web.png", 192, 144, 2, web)
json.dump(["".join(map(str, r)) for r in G], open(out + "/SMP-CO_rows.json", "w"))
for row in G: print("".join(".#"[v] for v in row))
