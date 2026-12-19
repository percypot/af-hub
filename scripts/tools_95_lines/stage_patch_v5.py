import json,sys,re
inp,src4,out=sys.argv[1:4]
s=open(inp).read()
i=s.find('const LINES'); st=s.find('[',i); old,e=json.JSONDecoder().raw_decode(s,st)
ob={l['id']:l for l in old}
S4=json.load(open(src4))['lines']; new=[]
for l in S4:
    d={'id':l['id'],'s':l['derived']['start'],'e':l['derived']['end'],'spk':l['content']['speaker'],'t':l['content']['words']}
    o=ob.get(l['id'])
    if o and all((abs(o[k]-d[k])<.004 if k in 'se' else o[k]==d[k]) for k in d): d=o
    elif o: print('changed',l['id'],o,d)
    new.append(d)
s=s[:st]+json.dumps(new,ensure_ascii=False)+s[e:]
def sub(x,y,n=1):
    global s
    assert s.count(x)==n,(x,s.count(x)); s=s.replace(x,y)
sub("const NAME={LIAM:'Liam',WILL:'Will'};","const NAME={LIAM:'Liam',WILL:'Will'}; const lno=(l,i)=>{const m=/^ln-0*(\\d+)([a-z]*)$/.exec(l.id||'');return m?m[1]+m[2]:String(i+1)};")
sub("<summary><span>${i+1}</span>","<summary><span>${lno(l,i)}</span>")
sub("im.alt='Shot for line '+(i+1);th.append(im)","im.alt='Shot for line '+lno(l,i);th.append(im)")
sub("$('empty').textContent='No shot for line '+(i+1)+' yet. Add one in Shots.'","$('empty').textContent='No shot for line '+lno(l,i)+' yet. Add one in Shots.'")
sub("<span>Line ${i+1} of ${LINES.length}</span>","<span>Line ${lno(l,i)} · ${i+1} of ${LINES.length}</span>")
rehome=("(async()=>{DB=await openDB();await loadImgs();"
 "let moved=0;[['ln-0010','ln-0010b','10'],['ln-0011','ln-0011b','11'],['ln-0018','ln-0018a','18'],['ln-0050','ln-0050aaa','50'],['ln-0012','ln-0013','12']].forEach(([o,to,n])=>{if(!(S[o]||IMG[o])||S[to]||IMG[to])return;"
 "const x=Object.assign({},S[o]||{});if(x.status==='Final')x.status='Picked';x.note='Moved from the old line '+n+' when it was split. Check it still fits this piece.'+(x.note?' '+x.note:'');S[to]=x;if(IMG[o])putImg(to,IMG[o]);moved++});"
 "if(moved){save();const fn=$('fnote');if(fn)fn.textContent=moved+' shot'+(moved>1?'s':'')+' moved from lines that are now split. Each one is marked in its note.'}"
 "redraw()})();")
sub("(async()=>{DB=await openDB();await loadImgs();redraw()})();",rehome)
sub("<title>Screenplay Stage v0.1</title>","<title>Screenplay Stage v0.5</title>")
sub('<p class="ver">v0.1 · the film, line by line</p>','<p class="ver">v0.5 · the film, line by line · 97 lines from Soundtrack Source v0007</p>')
open(out,'w').write(s); print('ok',len(new))
