import json,copy
v8=json.load(open('/home/claude/af-hub/files/lipsync/v0008/AF_LipSync_v0008.json'))
s6=json.load(open('/home/claude/af-hub/files/soundtrack/v0006/AF_SoundtrackSource_v0006.json'))
v9=copy.deepcopy(v8); L=v9['lines']
i=[x['id'] for x in L].index('ln-0012'); a,b=L[i],L[i+1]; assert b['id']=='ln-0013' and a['end']==b['start'] and a['speaker']==b['speaker']=='WILL'
b['start']=a['start']; b['cues']=a['cues']+b['cues']; b['words']=a['words']+b['words']; del L[i]
def bt(lines):
    out={}
    for spk in('LIAM','WILL'):
        t=[];pos=0
        for x in sorted([x for x in lines if x['speaker']==spk],key=lambda x:x['start']):
            assert x['start']>=pos
            if x['start']>pos: t.append({'shape':'X','start':pos,'end':x['start']})
            t.extend(dict(c) for c in x['cues']); pos=x['end']
        out[spk]=t
    return out
assert bt(v9['lines'])==v8['tracks']  # same audio-to-shape timeline, only grouping changed
v9['tracks']=bt(v9['lines']); v9['revision']='v0009'
v9['readme']=v8['readme']+["v0009 (2026-12-19): ln-0012 ('yes') is joined into Will's ln-0013, which now starts at 74.9 s with 'yes it was said...'. The id ln-0012 is retired. Mouth shapes unchanged. 97 lines."]
v9['revisionNotes']="As v0008, with Will's 'yes' (old ln-0012) joined into ln-0013. ln-0012 retired. 97 lines."
json.dump(v9,open('/home/user/v9out/AF_LipSync_v0009.json','w'),indent=1)
s7=copy.deepcopy(s6); SL=s7['lines']
i=[x['id'] for x in SL].index('ln-0012'); a,b=SL[i],SL[i+1]
b['content']['words']=a['content']['words']+' '+b['content']['words']; b['content']['audio']['sampleStart']=a['content']['audio']['sampleStart']
b['hash']=None; b['mergedFrom']=['ln-0012','ln-0013']; b['derived']['start']=a['derived']['start']
wt=s7['wordTimes']['lines']; wt['ln-0013']=wt['ln-0012']+wt['ln-0013']; del wt['ln-0012']; del SL[i]
for k,x in enumerate(SL): x['order']['index']=k
s7['source']['version']=7
s7['revisionNotes']=("v0007 (2026-12-19): v0006 with ln-0012 ('yes', Will) joined into ln-0013, which now starts at 74.9 s. ln-0012 is retired. "
  "ln-0013's hash is null because its audio changed. 97 lines, same ids, speakers and times as AF_LipSync_v0009.")
json.dump(s7,open('/home/user/v9out/AF_SoundtrackSource_v0007.json','w'),indent=1)
A=[(x['id'],x['speaker'],x['start'],x['end']) for x in v9['lines']]; B=[(x['id'],x['content']['speaker'],x['content']['audio']['sampleStart'],x['content']['audio']['sampleEnd']) for x in SL]
print('lines',len(A),'match',A==B); print([x for x in SL if x['id']=='ln-0013'][0]['content']['words'][:50])
