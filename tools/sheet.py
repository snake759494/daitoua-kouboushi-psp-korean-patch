"""contact sheets of work/tex images with ids. usage: sheet.py out pattern..."""
import sys,glob,os,fnmatch
from PIL import Image,ImageDraw
out=sys.argv[1];F=[]
for p in sys.argv[2:]: F+=sorted(glob.glob('work/tex/'+p))
W=1500;H=1500;pg=0;x=y=rh=0;im=None;d=None
def new():
    global im,d,x,y,rh
    im=Image.new('RGB',(W,H),(70,40,90));d=ImageDraw.Draw(im);x=y=rh=0
def flush():
    global pg
    im.crop((0,0,W,min(H,y+rh+4))).save(f'{out}{pg:02d}.png');pg+=1
new()
for f in F:
    t=Image.open(f).convert('RGBA')
    s=2 if t.width<=256 and t.height<=160 else 1
    t=t.resize((t.width*s,t.height*s),0)
    nm=os.path.basename(f)[:-4].split('~')[-1].replace('.ZPC','').replace('LD_','')
    w=max(t.width,len(nm)*6)+6;h=t.height+14
    if x+w>W: x=0;y+=rh;rh=0
    if y+h>H: flush();new()
    d.text((x,y),nm,fill=(255,255,0)); im.paste(t,(x,y+11),t); x+=w; rh=max(rh,h)
flush();print(pg,len(F))
