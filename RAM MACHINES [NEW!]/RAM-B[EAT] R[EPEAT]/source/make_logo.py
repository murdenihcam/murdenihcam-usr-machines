import zlib, struct, sys
G = [[0]*32 for _ in range(24)]
def fill(r0,r1,c0,c1):
    for r in range(r0,r1+1):
        for c in range(c0,c1+1): G[r][c]=1
# RAM header, identical to RAM-GR/PS/ST
hdr = ["00111111111011111111100111111100","00111000000000000000101100111100",
       "00111000000011111111101100001100","00111000000011111111101100001100"]
for i,s in enumerate(hdr): G[1+i]=[int(ch) for ch in s]
# big "b": stem on top, closed bowl below (3-row bands like g/p)
fill(6,17,2,6); fill(9,11,2,14); fill(12,14,11,14); fill(15,17,2,14)
# big "r": same glyph as RAM-GR
fill(6,8,17,29); fill(9,17,17,21)
# small word "repeat", glyphs taken from gran/pitch/stretch
gl = {'r':["111","100","100","100"],'e':["111","111","100","111"],'p':["111","101","111","100"],
      'a':["111","001","111","111"],'t':["010","111","010","011"]}
x=4
for ch in "repeat":
    for r,s in enumerate(gl[ch]):
        for c,b in enumerate(s): G[19+r][x+c]=int(b)
    x+=4
out=sys.argv[1]
open(out+"/ram_brpt.pbm","w",newline="\n").write("P1\n32 24\n"+"".join(" ".join(map(str,row))+"\n" for row in G))
def png(path,w,h,ct,rows):
    raw=b"".join(b"\0"+bytes(r) for r in rows)
    ch=lambda t,d: struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    open(path,"wb").write(b"\x89PNG\r\n\x1a\n"+ch(b"IHDR",struct.pack(">IIBBBBB",w,h,8,ct,0,0,0))+ch(b"IDAT",zlib.compress(raw,9))+ch(b"IEND",b""))
png(out+"/RAM-BR_logo.png",32,24,6,[sum(([0,0,0,255] if v else [255,255,255,255] for v in row),[]) for row in G])
web=[]
for row in G:
    line=sum(([0,0,0] if v else [205,40,36])*6 for v in row) if False else sum((([0,0,0] if v else [205,40,36])*6 for v in row),[])
    web += [line]*6
png(out+"/RAM-BR_web.png",192,144,2,web)
for row in G: print("".join(".#"[v] for v in row))
