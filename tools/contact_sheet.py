from PIL import Image, ImageDraw
import os, glob, sys
root = sys.argv[1] if len(sys.argv)>1 else os.path.expanduser('~/workspace/solocraft')
IDS = {'草':'grass','草側面':'grass_side','泥土':'dirt','石頭':'stone','碎石':'gravel',
'沙子':'sand','基底岩':'bedrock','原木':'log','原木頂':'log_top','樹葉':'leaves',
'木板':'planks','玻璃':'glass','煤礦石':'coal_ore','磚塊':'brick','雪':'snow','水':'water',
'炸彈':'bomb','核彈':'nuke','黑洞炸彈':'blackhole_bomb','虛空炸彈':'void_bomb',
'錯誤紋理':'error','工作台':'crafting_table','工作台側面':'table_side','煤炭':'coal',
'木棍':'stick','木鎬':'wood_pick','石鎬':'stone_pick','火把':'torch','蘋果':'apple',
'圓石':'cobblestone','苔石':'mossy','石磚':'stone_brick','砂岩':'sandstone','黏土':'clay',
'冰':'ice','仙人掌':'cactus','南瓜':'pumpkin','鐵礦石':'iron_ore','鐵錠':'iron_ingot','鐵鎬':'iron_pick'}
files = []
for d in ('assets-normalized','assets-generated'):
    for f in sorted(glob.glob(os.path.join(root,d,'*.png'))):
        name = os.path.splitext(os.path.basename(f))[0]
        if name not in [n for n,_ in files]:
            files.append((name,f))
order = list(IDS)
files.sort(key=lambda t: order.index(t[0]) if t[0] in order else 99)
cell,label_h,cols = 180,28,5
rows = (len(files)+cols-1)//cols
sheet = Image.new('RGBA',(cols*cell,rows*(cell+label_h)),(245,245,245,255))
d = ImageDraw.Draw(sheet)
for i,(name,f) in enumerate(files):
    im = Image.open(f).convert('RGBA')
    bbox = im.getchannel('A').getbbox()
    crop = im.crop(bbox) if bbox else im
    scale = min(160/crop.width,160/crop.height)
    nw,nh = max(1,int(crop.width*scale)),max(1,int(crop.height*scale))
    thumb = crop.resize((nw,nh),Image.NEAREST)
    cx,cy = (i%cols)*cell,(i//cols)*(cell+label_h)
    d.rectangle([cx+8,cy+8,cx+cell-8,cy+cell-8],fill=(225,225,225,255))
    sheet.alpha_composite(thumb,(cx+(cell-nw)//2,cy+(cell-nh)//2))
    d.text((cx+10,cy+cell+4),IDS.get(name,name),fill=(20,20,20,255))
out = os.path.join(root,'preview','contact-sheet.png')
sheet.convert('RGB').save(out)
print(out,sheet.size,len(files),'textures')
