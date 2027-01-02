import json,base64,io,hashlib
from PIL import Image
a=json.load(open('workspace/solocraft/assets.json'))
out={}
for k,v in a.items():
    if k=='水': continue
    im=Image.open(io.BytesIO(base64.b64decode(v.split(',')[1]))).convert('RGBA')
    small=im.resize((16,16),Image.NEAREST)
    px=small.load()
    for y in range(16):
        for x in range(16):
            r,g,b,al=px[x,y]
            if al>10:
                h=int(hashlib.md5(f"{k}{x},{y}".encode()).hexdigest()[:2],16)
                f=0.94+ (h%13)/100.0
                px[x,y]=(min(255,int(r*f)),min(255,int(g*f)),min(255,int(b*f)),al)
    big=small.resize((128,128),Image.NEAREST)
    buf=io.BytesIO();big.save(buf,format='PNG',optimize=True)
    out[k]='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
json.dump(out,open('workspace/solocraft/assets.json','w'),ensure_ascii=False)
print(len(out),'textures 16x16')
