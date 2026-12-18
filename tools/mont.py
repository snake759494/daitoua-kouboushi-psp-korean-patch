import sys
from PIL import Image
n=sys.argv[2:]; c=2; s=(720,408) if len(n)>2 else (960,544)
im=Image.new('RGB',(s[0]*min(c,len(n)),s[1]*((len(n)+c-1)//c)))
for i,x in enumerate(n): im.paste(Image.open(f'work/shots/{x}.png').convert('RGB').resize(s),((i%c)*s[0],(i//c)*s[1]))
im.save('work/shots/%s.png'%sys.argv[1])
