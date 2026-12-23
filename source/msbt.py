import sys,struct
sys.path.insert(0,"/opt/peanuts-work/peanuts-native-latest/dm/tools")
import nup
n=nup.Nup("/opt/peanuts-work/kirby-game/Kirby and the Forgotten Land [01004D300C5AE000][v65536].nup")
def msbt(data):
    nsec=struct.unpack_from("<H",data,0x0E)[0]; off=0x20; labels={}; txt_off=None; txt_count=0
    for i in range(nsec):
        magic=data[off:off+4]; size=struct.unpack_from("<I",data,off+4)[0]; body=off+0x10
        if magic==b"LBL1":
            groups=struct.unpack_from("<I",data,body)[0]
            for g in range(groups):
                cnt,goff=struct.unpack_from("<II",data,body+4+g*8); p=body+goff
                for j in range(cnt):
                    ln=data[p]; p+=1; lab=data[p:p+ln].decode(); p+=ln
                    labels[struct.unpack_from("<I",data,p)[0]]=lab; p+=4
        elif magic==b"TXT2":
            txt_count=struct.unpack_from("<I",data,body)[0]; txt_off=body
        off=(body+size+15)//16*16
    out={}
    if txt_off is not None:
        for i in range(txt_count):
            o=struct.unpack_from("<I",data,txt_off+4+i*4)[0]; p=txt_off+o; s=[]
            while True:
                u=struct.unpack_from("<H",data,p)[0]; p+=2
                if u==0: break
                if u==0x000E:
                    grp,typ,ln=struct.unpack_from("<HHH",data,p); p+=6+ln; s.append(f"<{grp}.{typ}>"); continue
                if u==0x000F:
                    p+=4; continue
                s.append(chr(u))
            out[labels.get(i,str(i))]="".join(s)
    return out
def load(lang,f):
    return msbt(n.read(n.find(f"update/65536/romfs/msg/Kirby15/{lang}/{f}")))
