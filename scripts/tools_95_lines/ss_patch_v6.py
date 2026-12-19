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
        if o['spk']!=l['content']['speaker']: o['spk']=l['content']['speaker']; print('speaker',i_d)
        if o['text']!=l['content']['words']: o['text']=l['content']['words']; print('text',i_d)
        if abs(o['s']-st)>.004 or abs(o['e']-en)>.004: o['s'],o['e']=round(st,5),round(en,5); print('retimed',i_d)
        newL.append(o)
    else:
        st,en=a['sampleStart'],a['sampleEnd']
        x=any(o[1]!=l['content']['speaker'] and o[2]<en and o[3]>st for o in spans)
        newL.append({'id':i_d,'s':round(st/48000,5),'e':round(en/48000,5),'spk':l['content']['speaker'],'text':l['content']['words'],'w':[],'x':x})
assert len(newL)==97
s=s[:i]+json.dumps(newL,ensure_ascii=False,separators=(',',':'))+s[j:]
s=s.replace('<p class="sample">81 lines from a local Whisper pass, times tightened against the recording, not yet checked by ear.</p>',
 '<p class="sample">97 lines from a local Whisper pass, times tightened against the recording, not yet checked by ear. Lines 10, 11, 18 and 50 are split into short lines to match lip sync v9 and Source export v0007; lines 10, 11 and 18 were split by ear, and Will’s “yes” (the old line 12) is joined into line 13. You can now switch a line’s speaker and join any line with the next one.</p>',1)
old_base='|'.join(l['id'] for l in oldL); BASE98="L001|L002|L003|L004|L005|L006|L007|L008|L009|L010a|L010b|L010c|L011a|L011b|L011c|L011d|L011e|L012|L013|L014|L015|L016|L017|L018a|L018b|L018c|L018d|L018e|L018f|L018g|L018h|L018i|L019|L020|L021|L022|L023|L024|L025|L026|L027|L028|L029|L030|L031|L032|L033|L034|L035|L036|L037|L038|L039|L040|L041|L042|L043|L044|L045|L046|L047|L048|L049|L050aaa|L050aab|L050ab|L050b|L051|L052|L053|L054|L055|L056|L057|L058|L059|L060|L061|L062|L063|L064|L065|L066|L067|L068|L069|L070|L071|L072|L073|L074|L075|L076|L077|L078|L079|L080|L081"; BASE95="L001|L002|L003|L004|L005|L006|L007|L008|L009|L010a|L010b|L010c|L011a|L011b|L012|L013|L014|L015|L016|L017|L018a|L018b|L018c|L018d|L018e|L018f|L018g|L018h|L018i|L019|L020|L021|L022|L023|L024|L025|L026|L027|L028|L029|L030|L031|L032|L033|L034|L035|L036|L037|L038|L039|L040|L041|L042|L043|L044|L045|L046|L047|L048|L049|L050aaa|L050aab|L050ab|L050b|L051|L052|L053|L054|L055|L056|L057|L058|L059|L060|L061|L062|L063|L064|L065|L066|L067|L068|L069|L070|L071|L072|L073|L074|L075|L076|L077|L078|L079|L080|L081"
s=s.replace("const KEY='af-soundtrack-source-full-v1', BASE=L.map(l=>l.id).join('|');",
 "const KEY='af-soundtrack-source-full-v5', BASE=L.map(l=>l.id).join('|'), OLDKEY='af-soundtrack-source-full-v1', OLDS=[['af-soundtrack-source-full-v4',"+json.dumps(BASE98)+",'98-line'],['af-soundtrack-source-full-v3',"+json.dumps(BASE98)+",'earlier 98-line'],['af-soundtrack-source-full-v2',"+json.dumps(BASE95)+",'95-line'],['af-soundtrack-source-full-v1',"+json.dumps(old_base)+",'81-line']];",1)
mig = ("function migrateOld(){ try{ if(localStorage.getItem(KEY)) return false; let d=null, from=''; for(const [k,b,nm] of OLDS){ const x=JSON.parse(localStorage.getItem(k)||'null'); if(x&&x.base===b&&Array.isArray(x.L)){ d=x; from=nm; break; } } if(!d) return false; "
 "const by={}; d.L.forEach(x=>{ by[x.id]=x; }); let n=0; const dropped=[]; "
 "d.L.forEach(x=>{ const edited=Math.abs(x.s-x.os)>.004||Math.abs(x.e-x.oe)>.004||(x.cuts&&x.cuts.length); if(!edited) return; const l=L.find(o=>o.id===x.id); if(!l){ dropped.push(x.id); return; } if(Math.abs(l.os-x.os)>.004||Math.abs(l.oe-x.oe)>.004){ dropped.push(x.id); return; } l.s=x.s; l.e=x.e; l.cuts=(x.cuts||[]).map(c=>c.slice()); n++; }); "
 "persist(); $('savenote').textContent='This is the 97-line version. '+(n?n+' trimmed or cut line'+(n>1?'s':'')+' carried over from the '+from+' version. ':'')+(dropped.length?'Not carried over (these lines are now split or retimed): '+dropped.join(', ')+'. ':'')+'The '+from+' version keeps its own saved edits.'; return true; }catch(e){ return false; } } ")
s=s.replace("function revive(){ try{", mig+"function revive(){ try{",1)
s=s.replace("if(!revive()) $('savenote')","if(!revive()&&!migrateOld()) $('savenote')",1)
s=s.replace("let v=1; try{ v=(+localStorage.getItem(KEY+'-exp')||0)+1;","let v=1; try{ v=(+localStorage.getItem(KEY+'-exp')||Math.max(7,+localStorage.getItem('af-soundtrack-source-full-v4-exp')||0,+localStorage.getItem('af-soundtrack-source-full-v3-exp')||0,+localStorage.getItem('af-soundtrack-source-full-v2-exp')||0,+localStorage.getItem(OLDKEY+'-exp')||0))+1;",1)
s=s.replace('<title>Soundtrack Source</title>','<title>Soundtrack Source v6</title>',1)
assert s.count('migrateOld')==2 and 'OLDS=' in s and "Math.max(7" in s and '97 lines from' in s
open(out,'w').write(s); print('ok',len(newL))
