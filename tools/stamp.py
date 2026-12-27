# run before every push: gives changed files a new address so no phone keeps an old copy
import hashlib,os,re,json
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
code=['tune.js','core.js','sound.js','main.js','style.css'];art=sorted('art/'+f for f in os.listdir('art'));snd=sorted('snd/'+f for f in os.listdir('snd'));fonts=sorted('fonts/'+f for f in os.listdir('fonts'))
h=hashlib.sha1()
for f in code+art+snd+fonts:h.update(open(f,'rb').read())
h.update(re.sub(r'\?v=\w+','',open('index.html').read()).encode());v=h.hexdigest()[:10]
s=open('index.html').read();s=re.sub(r'\?v=\w+','?v='+v,s);open('index.html','w').write(s)
css={'art/skill.png','art/ob.png','art/title.png','art/slab.png','art/small.png','art/ores.png','art/famface.png','art/obelisk.png'}
L=['./']+[f+'?v='+v for f in code]+[f if f in css or 'icon' in f else f+'?v='+v for f in art if 'thumb' not in f]+[f+'?v='+v for f in snd]+fonts+['manifest.webmanifest']
w=open('sw.js').read();w=re.sub(r"V = '\w+'",f"V = '{v}'",w);w=re.sub(r'FILES = \[.*?\];','FILES = '+json.dumps(L)+';',w,count=1,flags=re.S);open('sw.js','w').write(w);print(v,len(L),'files')
