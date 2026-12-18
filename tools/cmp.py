"""원본/한글 나란히 비교 시트: python tools/cmp.py 출력 번호..."""
import sys,numpy as np;sys.path.insert(0,'tools')
import seg,measure
from PIL import Image,ImageDraw
def main(out,ids,W=1900,S=2):
    x=y=rh=0; im=Image.new('RGB',(W,1900),(70,40,90)); d=ImageDraw.Draw(im)
    for i in ids:
        o=seg.load(i); n=Image.fromarray(measure.new(i)); s=S if o.width<=330 else 1
        o=o.resize((o.width*s,o.height*s),0);n=n.resize(o.size,0)
        hor=o.width<200; w=o.width*(2 if hor else 1)+12; h=o.height*(1 if hor else 2)+16
        if x+w>W: x=0;y+=rh;rh=0
        if y+h>1900: print('넘침',i); break
        d.text((x,y),str(i),fill=(255,255,0)); im.paste(o,(x,y+12),o); p=(x+o.width+3,y+12) if hor else (x,y+12+o.height+2); im.paste(n,p,n); x+=w; rh=max(rh,h)
    im.crop((0,0,W,min(1900,y+rh))).save(out)
if __name__=='__main__': main(sys.argv[1],[int(v) for v in sys.argv[2:]])
