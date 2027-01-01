from PIL import Image
import os, glob, collections, json
import sys
root=sys.argv[1] if len(sys.argv)>1 else os.path.expanduser('~/workspace/solocraft')
os.makedirs(os.path.join(root,'preview'),exist_ok=True)
files=sorted(glob.glob(os.path.join(root,'textures','*.png')))
out=[]
for f in files:
    im=Image.open(f).convert('RGBA')
    alpha=im.getchannel('A')
    bbox=alpha.getbbox()
    crop=im.crop(bbox) if bbox else im
    colors=collections.Counter(crop.getdata())
    # ignore transparent
    colors={k:v for k,v in colors.items() if k[3]>10}
    top=sorted(colors.items(), key=lambda x:-x[1])[:8]
    out.append(dict(name=os.path.basename(f), size=im.size, bbox=bbox, crop_size=crop.size, unique_colors=len(colors), top=[('#%02x%02x%02x'%k[:3],v) for k,v in top]))
    print(out[-1])
with open(os.path.join(root,'preview','texture-analysis.json'),'w',encoding='utf-8') as fh:
    json.dump(out,fh,ensure_ascii=False,indent=2)
# contact sheet cropped, nearest
cell=180; label_h=28; cols=4; rows=(len(files)+cols-1)//cols
sheet=Image.new('RGBA',(cols*cell, rows*(cell+label_h)),(245,245,245,255))
from PIL import ImageDraw
d=ImageDraw.Draw(sheet)
for idx,f in enumerate(files):
    im=Image.open(f).convert('RGBA'); bbox=im.getchannel('A').getbbox(); crop=im.crop(bbox)
    # scale to fit 160
    scale=min(160/crop.width,160/crop.height)
    nw=max(1,int(crop.width*scale)); nh=max(1,int(crop.height*scale))
    thumb=crop.resize((nw,nh),Image.NEAREST)
    x=(idx%cols)*cell+(cell-nw)//2; y=(idx//cols)*(cell+label_h)+(cell-nh)//2
    # checker-ish bg
    d.rectangle([ (idx%cols)*cell+8,(idx//cols)*(cell+label_h)+8,(idx%cols+1)*cell-8,(idx//cols)*(cell+label_h)+cell-8],fill=(225,225,225,255))
    sheet.alpha_composite(thumb,(x,y))
    d.text(((idx%cols)*cell+10,(idx//cols)*(cell+label_h)+cell+4),os.path.basename(f),fill=(20,20,20,255))
sheet.convert('RGB').save(os.path.join(root,'preview','contact-sheet.png'))
print('sheet',sheet.size)
