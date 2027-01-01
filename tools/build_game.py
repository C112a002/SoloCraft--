import json, os, sys
root=sys.argv[1] if len(sys.argv)>1 else os.path.expanduser('~/workspace/solocraft')
tpl=open(os.path.join(root,'game-template.html'),encoding='utf-8').read()
assets=open(os.path.join(root,'assets.json'),encoding='utf-8').read()
assert '__ASSETS__' in tpl
html=tpl.replace('__ASSETS__',assets)
out=os.path.join(root,'SoloCraft.html')
open(out,'w',encoding='utf-8').write(html)
print(out,len(html))
# GitHub Pages entry: root URL opens the game directly
idx=os.path.join(root,'index.html')
open(idx,'w',encoding='utf-8').write(html)
print(idx,len(html))
