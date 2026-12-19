import json,re,sys
src_html, src3_json, out = sys.argv[1:4]
s=open(src_html).read()
i=s.find('const L=[')+8; j=s.find('];',i)+1
oldL=json.loads(s[i:j]); old_by={l['id']:l for l in oldL}
S3=json.load(open(src3_json))['lines']
def lid(x): return 'L'+x[3:].lstrip('0').rjust(3,'0') if False else 'L'+str(int(re.match(r'ln-(\d{4})',x).group(1))).rjust(3,'0')+x[7:]
spans=[(l['id'],l['content']['speaker'],l['content']['audio']['sampleStart'],l['content']['audio']['sampleEnd']) for l in S3]
newL=[]
for l in S3:
    i_d=lid(l['id']); a=l['content']['audio']
    if i_d in old_by and 'splitFrom' not in l:
        o=dict(old_by[i_d]); st,en=a['sampleStart']/48000,a['sampleEnd']/48000
        if abs(o['s']-st)>.004 or abs(o['e']-en)>.004: o['s'],o['e']=round(st,5),round(en,5); print('retimed',i_d)
        newL.append(o)
    else:
        st,en=a['sampleStart'],a['sampleEnd']
        x=any(o[1]!=l['content']['speaker'] and o[2]<en and o[3]>st for o in spans)
        newL.append({'id':i_d,'s':round(st/48000,5),'e':round(en/48000,5),'spk':l['content']['speaker'],'text':l['content']['words'],'w':[],'x':x})
assert len(newL)==95
s=s[:i]+json.dumps(newL,ensure_ascii=False,separators=(',',':'))+s[j:]
s=s.replace('<p class="sample">81 lines from a local Whisper pass, times tightened against the recording, not yet checked by ear.</p>',
 '<p class="sample">95 lines from a local Whisper pass, times tightened against the recording, not yet checked by ear. Lines 10, 11, 18 and 50 are split into short lines to match lip sync v6 and Source export v0004; lines 10, 11 and 18 were split by ear.</p>',1)
old_base='|'.join(l['id'] for l in oldL)
s=s.replace("const KEY='af-soundtrack-source-full-v1', BASE=L.map(l=>l.id).join('|');",
 "const KEY='af-soundtrack-source-full-v2', BASE=L.map(l=>l.id).join('|'), OLDKEY='af-soundtrack-source-full-v1', OLD_BASE="+json.dumps(old_base)+", SPLIT_ROOTS=['L010','L011','L018','L050'];",1)
mig = ("function migrateOld(){ try{ if(localStorage.getItem(KEY)) return false; const d=JSON.parse(localStorage.getItem(OLDKEY)||'null'); if(!d||d.base!==OLD_BASE||!Array.isArray(d.L)) return false; "
 "const by={}; d.L.forEach(x=>{ by[x.id]=x; }); let n=0; const dropped=[]; "
 "d.L.forEach(x=>{ const edited=Math.abs(x.s-x.os)>.004||Math.abs(x.e-x.oe)>.004||(x.cuts&&x.cuts.length); if(!edited) return; const l=L.find(o=>o.id===x.id); if(!l||SPLIT_ROOTS.some(r=>x.id.startsWith(r))){ dropped.push(x.id); return; } if(Math.abs(l.os-x.os)>.004||Math.abs(l.oe-x.oe)>.004){ dropped.push(x.id); return; } l.s=x.s; l.e=x.e; l.cuts=(x.cuts||[]).map(c=>c.slice()); n++; }); "
 "$('savenote').textContent='This is the 95-line version. '+(n?n+' trimmed or cut line'+(n>1?'s':'')+' carried over from the 81-line version. ':'')+(dropped.length?'Not carried over (these lines are now split): '+dropped.join(', ')+'. ':'')+'The 81-line version keeps its own saved edits.'; setTimeout(persist,0); return true; }catch(e){ return false; } } ")
s=s.replace("function revive(){ try{", mig+"function revive(){ try{",1)
s=s.replace("if(!revive()) $('savenote')","if(!revive()&&!migrateOld()) $('savenote')",1)
s=s.replace("let v=1; try{ v=(+localStorage.getItem(KEY+'-exp')||0)+1;","let v=1; try{ v=(+localStorage.getItem(KEY+'-exp')||Math.max(3,+localStorage.getItem(OLDKEY+'-exp')||0))+1;",1)
s=s.replace('<title>Soundtrack Source</title>','<title>Soundtrack Source v3</title>',1)
assert s.count('migrateOld')==2 and 'OLD_BASE' in s and "Math.max(3" in s and '95 lines from' in s
open(out,'w').write(s); print('ok',len(newL))
