import sys
p=sys.argv[1]; s=open(p).read()
def sub(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
# undo keeps speaker too
sub("L:L.map(o=>[o,o.s,o.e,o.cuts.map(c=>c.slice())])})","L:L.map(o=>[o,o.s,o.e,o.cuts.map(c=>c.slice()),o.spk])})")
sub("x.L.forEach(([o,S,E,C])=>{ o.s=S; o.e=E; o.cuts=C.map(c=>c.slice()); L.push(o); });","x.L.forEach(([o,S,E,C,K])=>{ o.s=S; o.e=E; o.cuts=C.map(c=>c.slice()); if(K) o.spk=K; L.push(o); });")
# saved edits keep joins
sub("function ser(o){ return {id:o.id,s:o.s,e:o.e,os:o.os,oe:o.oe,spk:o.spk,x:o.x,text:o.text,w:o.w,cuts:o.cuts,j:o.joined?ser(o.joined):null}; }",
    "function ser(o){ return {id:o.id,s:o.s,e:o.e,os:o.os,oe:o.oe,spk:o.spk,x:o.x,text:o.text,w:o.w,cuts:o.cuts,mg:o.merged||null,j:o.joined?ser(o.joined):null}; }")
sub("const o={id:x.id,s:x.s,e:x.e,os:x.os,oe:x.oe,spk:x.spk,x:x.x,text:x.text,w:x.w,cuts:x.cuts||[]}; memo[x.id]=o;",
    "const o={id:x.id,s:x.s,e:x.e,os:x.os,oe:x.oe,spk:x.spk,x:x.x,text:x.text,w:x.w,cuts:x.cuts||[]}; if(x.mg) o.merged=x.mg; memo[x.id]=o;")
# buttons
sub('<button id="joinbtn" hidden>Join back into one line</button>',
    '<button id="joinbtn" hidden>Join back into one line</button><button id="spkbtn" type="button">Make this Will’s line</button><button id="joinnext" type="button">Join with next line</button>')
sub("$('joinbtn').hidden=!(l.joined&&L.filter(x=>x.joined===l.joined).length===2);",
    "$('joinbtn').hidden=!(l.joined&&L.filter(x=>x.joined===l.joined).length===2); $('spkbtn').textContent=l.spk==='LIAM'?'Make this Will’s line':'Make this Liam’s line'; $('joinnext').hidden=cur>=L.length-1; $('joinnext').title='Joins line '+(cur+1)+' and line '+(cur+2)+' into one line. It keeps the ID and speaker of the longer of the two.';")
handlers=("$('spkbtn').onclick=()=>{ const l=L[cur], i=cur; save('speaker change'); l.spk=l.spk==='LIAM'?'WILL':'LIAM'; build(); drawWaves(); pick(i,false); }; "
 "$('joinnext').onclick=()=>{ const i=cur, a=L[i], b=L[i+1]; if(!b) return; if(playing!==-1) stop(); save('join with next'); "
 "const keep=(b.e-b.s)>(a.e-a.s)?b:a; const m={id:keep.id, s:a.s, e:b.e, os:a.os, oe:b.oe, spk:keep.spk, x:!!(a.x||b.x), text:(a.text+' '+b.text).trim(), w:(a.w||[]).concat(b.w||[]), cuts:a.cuts.map(c=>c.slice()).concat(b.cuts.map(c=>c.slice())), merged:[].concat(a.merged||[a.id],b.merged||[b.id])}; "
 "if(b.s-a.e>.02) m.cuts.push([a.e,b.s]); m.cuts.sort((p,q)=>p[0]-q[0]); L.splice(i,2,m); build(); drawWaves(); pick(i,true); }; ")
sub("$('joinbtn').onclick=()=>{", handlers+"$('joinbtn').onclick=()=>{")
# export carries joins
sub("hash:await lineHash(l), derived:","...(l.merged?{mergedFrom:l.merged.map(x=>x.replace(/^L(\\d+)(.*)$/,(m,d,t)=>'ln-'+d.padStart(4,'0')+t))}:{}), hash:await lineHash(l), derived:")
open(p,'w').write(s); print('features ok')
