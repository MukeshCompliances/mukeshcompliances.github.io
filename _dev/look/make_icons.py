import glob,re,base64
from fontTools.ttLib import TTFont
from fontTools import subset,merge
s=open('_dev/index.html',encoding='utf8').read()+open('_dev/site/shim.html',encoding='utf8').read()
use={ord(c) for c in s if 0x2300<=ord(c)<0x2c00 or 0x1f000<=ord(c)<0x1fb00}
use|={0x21a9,0x21aa}
use-={ord(c) for c in "🔴🟢🟠🟡🔵✔✖✕⚠▸▾▲▼▶◀③①②④○✎➜🆕"}   # coloured dots carry meaning; plain text signs stay as they are
parts=[];got=set()
for f in sorted(glob.glob('/tmp/fbt/node_modules/@fontsource/noto-emoji/files/*-400-normal.woff2')):
    t=TTFont(f);cm=set(t.getBestCmap());w=(cm&use)-got
    if not w:continue
    o=subset.Options();o.layout_features=[];o.hinting=False;o.notdef_outline=False;o.drop_tables+=['GSUB','GPOS','GDEF','STAT']
    sb=subset.Subsetter(o);sb.populate(unicodes=w);sb.subset(t);got|=w;t.flavor=None;p=f'/tmp/p{len(parts)}.ttf';t.save(p);parts.append(p)
m=merge.Merger().merge(parts)
m.flavor='woff2';m.save('_dev/look/icons.woff2')
r=','.join('U+%X'%c for c in sorted(got));open('_dev/look/icons_range.txt','w').write(r)
import os;print(len(got),os.path.getsize('_dev/look/icons.woff2'),'missing',''.join(chr(c) for c in use-got))
