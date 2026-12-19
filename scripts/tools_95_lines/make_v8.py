import json,copy
v7=json.load(open('/home/claude/af-hub/files/lipsync/v0007/AF_LipSync_v0007.json'))
s5=json.load(open('/home/claude/af-hub/files/soundtrack/v0005/AF_SoundtrackSource_v0005.json'))
v8=copy.deepcopy(v7)
l=[x for x in v8['lines'] if x['id']=='ln-0012'][0]; assert l['speaker']=='LIAM'; l['speaker']='WILL'
def bt(lines):
    out={}
    for spk in('LIAM','WILL'):
        t=[];pos=0
        for x in sorted([x for x in lines if x['speaker']==spk],key=lambda x:x['start']):
            assert x['start']>=pos,(spk,x['id'])
            if x['start']>pos: t.append({'shape':'X','start':pos,'end':x['start']})
            t.extend(dict(c) for c in x['cues']); pos=x['end']
        out[spk]=t
    return out
assert bt(v7['lines'])==v7['tracks']
v8['tracks']=bt(v8['lines'])
v8['revision']='v0008'
v8['readme']=v7['readme']+["v0008 (2026-12-19): as v0007, but ln-0012 ('yes', 74.9-75.5 s) is Will's, not Liam's (Percy by ear), so it moves to the WILL track. Nothing else changed."]
v8['revisionNotes']="As v0007, with ln-0012 ('yes') changed from LIAM to WILL by Percy's ear. 98 lines."
json.dump(v8,open('/home/user/v8out/AF_LipSync_v0008.json','w'),indent=1)
s6=copy.deepcopy(s5)
o=[x for x in s6['lines'] if x['id']=='ln-0012'][0]; old_hash=o['hash']; o['content']['speaker']='WILL'; o['hash']=None; o['speakerWas']='LIAM'
s6['source']['version']=6
s6['revisionNotes']=("v0006 (2026-12-19): v0005 with ln-0012 ('yes') changed from LIAM to WILL by Percy's ear. Its hash is now null because the hash covers the speaker "
  "and needs the real audio to remake. 98 lines, same ids, speakers and times as AF_LipSync_v0008.")
json.dump(s6,open('/home/user/v8out/AF_SoundtrackSource_v0006.json','w'),indent=1)
a=[(x['id'],x['speaker'],x['start'],x['end']) for x in v8['lines']]; b=[(x['id'],x['content']['speaker'],x['content']['audio']['sampleStart'],x['content']['audio']['sampleEnd']) for x in s6['lines']]
print('match',a==b,len(a),'old hash',old_hash)
diff=[x['id'] for x,y in zip(v7['lines'],v8['lines']) if x!=y]; print('lines differing from v7',diff)
print('LIAM/WILL',sum(x['speaker']=='LIAM' for x in v8['lines']),sum(x['speaker']=='WILL' for x in v8['lines']))
