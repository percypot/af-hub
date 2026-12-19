import json,re,sys
inp,src4,out=sys.argv[1:4]
s=open(inp).read()
dec=json.JSONDecoder()
def rep_literal(s,name,newtext):
    i=s.find('const '+name+'='); st=i+len('const '+name+'=')
    _,e=dec.raw_decode(s,st); return s[:st]+newtext+s[e:]
S4=json.load(open(src4))
s=rep_literal(s,'SOURCE',json.dumps(S4,ensure_ascii=False,separators=(',',':')))
i=s.find('const BEATS0='); st=i+len('const BEATS0=')
beats,e=dec.raw_decode(s,st)
SPL={'ln-0010':['ln-0010a','ln-0010b','ln-0010c'],'ln-0011':['ln-0011a','ln-0011b','ln-0011c','ln-0011d','ln-0011e'],'ln-0050':['ln-0050aaa','ln-0050aab','ln-0050ab','ln-0050b'],'ln-0012':[]}
for b in beats:
    nl=[]
    for x in b['lineIds']: nl+=SPL.get(x,[x])
    b['lineIds']=nl
assert sum(len(b['lineIds']) for b in beats)==97, sum(len(b['lineIds']) for b in beats)
assert [x for b in beats for x in b['lineIds']]==[l['id'] for l in S4['lines']]
s=s[:st]+json.dumps(beats)+s[e:]
def sub1(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
sub1('const FLAGS={"ln-0018b":BYEAR,','const BYEAR2=\'Split by ear (Percy, 19 Dec): Will says this part. Word times are Whisper\\u2019s.\'; const FLAGS={"ln-0010a":BYEAR2,"ln-0010c":BYEAR2,"ln-0011a":"Liam\\u2019s scream, split off line 11 by ear (Percy: it ends at 66.7 s).","ln-0011c":"Liam\\u2019s \\u201Cwhat\\u201D, split by ear. Percy heard Will come back at about 70.2 s; the cut is at the silence just before, 69.99 s.","ln-0011e":"Liam, split by ear. Percy heard him start at about 72.68 s; the cut is at the end of the silence, 72.6 s.","ln-0018b":BYEAR,')
sub1("const KEY='af-study-v3',KEY2='af-study-v2',SRCKEY='af-study-source-v2',","const KEY='af-study-v7',KEY2='af-study-v6',KEY2B='af-study-v5',KEY2C='af-study-v4',KEY2D='af-study-v3',KEY2E='af-study-v2',SRCKEY='af-study-source-v6',")
sub1("if(j&&j.v===2){S=Object.assign(S,j);return 'carried'}}catch(e){}","if(j&&j.v===2){S=Object.assign(S,j);return 'carried'}}catch(e){}  for(const k of [KEY2B,KEY2C,KEY2D,KEY2E]){try{const j=JSON.parse(localStorage.getItem(k)||'null');if(j&&j.v===2){S=Object.assign(S,j);return 'carried'}}catch(e){}}")
sub1("if(sh.built[lid]&&l.hash&&sh.built[lid]!==l.hash)return 'stale'","if(sh.built[lid]&&(l.hash||/^moved from/.test(sh.built[lid]))&&sh.built[lid]!==l.hash)return 'stale'")
rehome=("// v0.15: Will's yes (old line 12) is joined into line 13. Shots made for line 13 before that are marked \"line changed\".\n"
 "(function(){const ids=S.byLine['ln-0013']||[];let n=0;for(const id of ids){const sh=S.shots[id];if(sh&&sh.built&&sh.built['ln-0013']&&!/^moved from/.test(sh.built['ln-0013'])){sh.built['ln-0013']='moved from the old line 13: it now starts with Will\\u2019s yes';n++}}if(n)S.log.push({at:new Date().toISOString(),what:'Line 13 now starts with Will\\u2019s yes. '+n+' shot'+(n===1?'':'s')+' marked as changed.'})})();\n"
 "// v0.13: lines 10, 11 and 50 are now split. Shots made for the whole line move to the piece in the old line's voice, marked \"line changed\" so you check them.\n"
 "[['ln-0010','ln-0010b','line 10'],['ln-0011','ln-0011b','line 11'],['ln-0050','ln-0050aaa','line 50'],['ln-0012','ln-0013','line 12']].forEach(([old,to,name])=>{if(byId.has(old)||!S.byLine[old])return;const ids=S.byLine[old];delete S.byLine[old];\n"
 " S.byLine[to]=(S.byLine[to]||[]).concat(ids);\n"
 " for(const id of ids){const sh=S.shots[id];if(!sh)continue;sh.covers=sh.covers.map(c=>c===old?to:c);sh.built[to]='moved from the old '+name;delete sh.built[old]}\n"
 " S.log.push({at:new Date().toISOString(),what:'The old '+name+(name==='line 12'?' is now joined into line 13. ':' is now split. ')+ids.length+' shot'+(ids.length===1?'':'s')+' moved to '+to.replace('ln-','')+' and marked as changed.'});});\n")
sub1("document.querySelectorAll('main section').forEach(sec=>{const h=sec.querySelector('h2')",rehome+"document.querySelectorAll('main section').forEach(sec=>{const h=sec.querySelector('h2')")
sub1("SRCNAME='AF_SoundtrackSource_v0002.json (built in)'","SRCNAME='AF_SoundtrackSource_v0007.json (built in)'")
sub1("<title>Storyboard Study v0.11</title>","<title>Storyboard Study v0.15</title>")
sub1('<p class="note" style="margin-top:4px">v0.11 · shot cards, first pass, redo, onion skin, layer locks, rough cut player, PNG export, act view · reads Soundtrack Source v0002 (line 18 split) ·',
     '<p class="note" style="margin-top:4px">v0.15 · 97 lines: reads Soundtrack Source v0007 (lines 10, 11, 18 and 50 split; Will’s yes joined into line 13) · shot cards, first pass, redo, onion skin, layer locks, rough cut player, PNG export, act view ·')
open(out,'w').write(s); print('ok')
