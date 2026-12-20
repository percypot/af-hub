"""Build a lip sync file from a Soundtrack Source export by carrying the previous
lip sync's mouth cues over by time. Usage: python lipsync_from_source.py SOURCE.json OLD_LIPSYNC.json OUT.json REVISION"""
import json,sys,copy
src,old,out,rev=sys.argv[1:5]
S=json.load(open(src));O=json.load(open(old))
R=O['source']['sampleRate'];sr=S['source'].get('sampleRate',R)
k=R/sr
cues=sorted([c for l in O['lines'] for c in l['cues']],key=lambda c:c['start'])
words=sorted([w for l in O['lines'] for w in l.get('words',[])],key=lambda w:w['start'])
def clip(items,a,b,cuts,shape=True):
    res=[]
    for c in items:
        s,e=max(c['start'],a),min(c['end'],b)
        if e<=s: continue
        res.append(dict(c,start=s,end=e))
    if shape:
        for x,y in cuts:  # cut stretches rest
            nr=[]
            for c in res:
                if c['end']<=x or c['start']>=y: nr.append(c);continue
                if c['start']<x: nr.append(dict(c,end=x))
                nr.append(dict(c,shape='X',start=max(c['start'],x),end=min(c['end'],y)))
                if c['end']>y: nr.append(dict(c,start=y))
            res=nr
        # fill holes with X
        full=[];t=a
        for c in res:
            if c['start']>t: full.append({'shape':'X','start':t,'end':c['start']})
            full.append(c);t=c['end']
        if t<b: full.append({'shape':'X','start':t,'end':b})
        m=[]
        for c in full:
            if m and m[-1]['shape']==c['shape'] and m[-1]['end']==c['start']: m[-1]['end']=c['end']
            else: m.append(dict(c))
        return m
    return res
lines=[]
for l in S['lines']:
    au=l['content']['audio'];a=round(au['sampleStart']*k);b=round(au['sampleEnd']*k)
    cuts=[(round(x*k),round(y*k)) for x,y in au.get('cuts',[])]
    lines.append({'id':l['id'],'speaker':l['content']['speaker'],'start':a,'end':b,'cues':clip(cues,a,b,cuts),'words':clip(words,a,b,cuts,False),**({'mergedFrom':l['mergedFrom']} if l.get('mergedFrom') else {})})
end=max(l['end'] for l in lines)
tracks={}
for h in ['LIAM','WILL']:
    cs=sorted([c for l in lines if l['speaker']==h for c in l['cues']],key=lambda c:c['start']);t=0;tr=[]
    for c in cs:
        if c['start']<t: c=dict(c,start=t)
        if c['end']<=c['start']: continue
        if c['start']>t: tr.append({'shape':'X','start':t,'end':c['start']})
        tr.append(c);t=c['end']
    if t<end: tr.append({'shape':'X','start':t,'end':end})
    tracks[h]=tr
J=copy.deepcopy(O);J['lines']=lines;J['tracks']=tracks;J['revision']=rev
J['source']=dict(O['source'],file=src.split('/')[-1])
J['revisionNotes']=f"{rev}: built from {src.split('/')[-1]} ({len(lines)} lines). Mouth cues and word times are carried over by time from {O['revision']}, clipped to each line, with cut stretches resting (X). Speakers, splits and joins follow the Source. Not re-run through Rhubarb; retimed or new lines are worth a Rhubarb pass."
J['readme']=O['readme']+[J['revisionNotes']]
json.dump(J,open(out,'w'))
print(len(lines),{h:len(t) for h,t in tracks.items()})
