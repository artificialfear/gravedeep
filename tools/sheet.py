import sys
from PIL import Image
d=sys.argv[1];I=[Image.open(f'{d}/{n}.png').convert('RGB') for n in sys.argv[3:]];W=Image.new('RGB',(sum(i.width for i in I),max(i.height for i in I)));x=0
for i in I:W.paste(i,(x,0));x+=i.width
W.save(sys.argv[2],quality=90)
