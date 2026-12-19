import sys, os
from PIL import Image, ImageDraw
out=sys.argv[1]; files=sys.argv[2:]
cols=2; w,h=960,600
rows=(len(files)+1)//2
sheet=Image.new("RGB",(w*cols,h*rows),(12,14,18)); d=ImageDraw.Draw(sheet)
for i,f in enumerate(files):
    im=Image.open(f).convert("RGB")
    x,y=(i%cols)*w,(i//cols)*h; sheet.paste(im,(x,y)); d.text((x+8,y+6),os.path.basename(f)[:-4],fill=(255,220,120))
sheet.save(out)
