import sys; sys.path.insert(0,"/tmp"); from msbt import load,n
files=[]
for root,dirs,fs in n.walk(n.find("update/65536/romfs/msg/Kirby15/CN_Chinese")):
    for f in fs:
        if f.endswith(".msbt"): files.append((root+"/"+f if root else f))
pairs=[]
for f in files:
    try:
        cn=load("CN_Chinese",f); en=load("US_English",f)
    except Exception as e:
        print(f,e); continue
    for k,v in en.items():
        if k in cn: pairs.append((f,k,v,cn[k]))
for kw in ["Star Coin","Rare Stone","Blueprint","Treasure Road","Copy Abilit","Evolution","Figure","Waddle Dee","Mission","Town Level","Waddle Live","cafe","Hidden","Best","rescued","Rescue","Collection","Power","Rapid","clear the stage","Clear"]:
    hits=[p for p in pairs if kw.lower() in p[2].lower()][:8]
    print("\n==",kw)
    for f,k,en,cn in hits: print(f,k,repr(en),"->",repr(cn))
