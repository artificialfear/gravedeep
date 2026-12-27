# run before every push: gives changed files a new address so no phone keeps an old copy
import hashlib,os,re,json
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
code=['tune.js','core.js','sound.js','main.js','style.css'];art=sorted('art/'+f for f in os.listdir('art'));snd=sorted('snd/'+f for f in os.listdir('snd'));fonts=sorted('fonts/'+f for f in os.listdir('fonts'))
# pictures named in the stylesheet carry their own content hash
pic=lambda m:f"url({m[1]}?v={hashlib.sha1(open(m[1],'rb').read()).hexdigest()[:8]})"
c=open('style.css').read();c=re.sub(r'url\((art/[\w-]+\.png)(?:\?v=\w+)?\)',pic,c);open('style.css','w').write(c);css=sorted(set(re.findall(r'url\((art/[^)]+)\)',c)))
h=hashlib.sha1()
for f in code+art+snd+fonts:h.update(open(f,'rb').read())
h.update(re.sub(r'\?v=\w+','',open('index.html').read()).encode());v=h.hexdigest()[:10]
s=open('index.html').read();s=re.sub(r'\?v=\w+','?v='+v,s);open('index.html','w').write(s)
L=['./']+[f+'?v='+v for f in code]+[f if 'icon' in f else f+'?v='+v for f in art if 'thumb' not in f]+css+[f+'?v='+v for f in snd]+fonts+['manifest.webmanifest']
w=open('sw.js').read();w=re.sub(r"V = '\w+'",f"V = '{v}'",w);w=re.sub(r'FILES = \[.*?\];','FILES = '+json.dumps(L)+';',w,count=1,flags=re.S);open('sw.js','w').write(w);print(v,len(L),'files')
