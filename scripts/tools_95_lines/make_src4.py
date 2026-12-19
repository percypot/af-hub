import json,copy,sys
s2=json.load(open('study_embedded_source_v0002.json'))
v3=json.load(open('/home/claude/af-hub/files/soundtrack/v0003/AF_SoundtrackSource_v0003.json'))
l6=json.load(open('/home/claude/af-hub/files/lipsync/v0006/AF_LipSync_v0006.json'))
by2={l['id']:l for l in s2['lines']}; by3={l['id']:l for l in v3['lines']}
wt=s2['wordTimes']['lines']
out=copy.deepcopy(s2); out['lines']=[]; nw={}
for i,l in enumerate(l6['lines']):
    if l['id'] in by2:
        o=copy.deepcopy(by2[l['id']]); nw[l['id']]=wt[l['id']]
    else:
        o=copy.deepcopy(by3[l['id']]); parent=o['splitFrom']
        o['derived']['wordTimesRef']='#/wordTimes/lines/'+l['id']
        st,en=o['content']['audio']['sampleStart'],o['content']['audio']['sampleEnd']
        l6w=[w for w in l['words'] if not w['word'].startswith('(')]
        conf={(w['word'],w['sampleStart']):w.get('conf') for w in wt[parent]}
        ws=[{'word':w['word'],'sampleStart':w['start'],'sampleEnd':w['end'],'conf':conf.get((w['word'],w['start']))} for w in l6w]
        # check the words match the line text
        nw[l['id']]=ws
    o['order']['index']=i
    out['lines'].append(o)
out['wordTimes']['lines']=nw
out['wordTimes']['from']=s2['wordTimes']['from']+'; for the new pieces of lines 10, 11 and 50, the word times are the ones in AF_LipSync_v0006 (line 50 stretched to its pieces, the first word of 10b and 11b starting at the cut)'
out['source']['version']=4
out['revisionNotes']=('v0004 (2026-12-19): the v0002 export (the newer one, with word times, real audio hashes for ln-0018a-i and ln-0071 trimmed so it no longer overlaps Will) '
  'with the splits AF_LipSync_v0006 uses: ln-0010a-c and ln-0011a-b (Percy by ear, 2026-12-19) and ln-0050aaa/aab/ab/b. 95 lines, same ids and speakers as AF_LipSync_v0006. '
  'New split lines have hash null (it needs the real audio) and splitFrom. Replaces v0003, which was built from the older v0001 and lacked the ln-0018 hashes and word times.')
json.dump(out,open(sys.argv[1],'w'),indent=1)
# checks
a=[(l['id'],l['speaker']) for l in l6['lines']]; b=[(l['id'],l['content']['speaker']) for l in out['lines']]
print('lines',len(out['lines']),'ids+speakers match lipsync v6',a==b)
td=[l['id'] for l,o in zip(l6['lines'],out['lines']) if (l['start'],l['end'])!=(o['content']['audio']['sampleStart'],o['content']['audio']['sampleEnd'])]
print('time differences vs lipsync',td)
print('null hashes',[l['id'] for l in out['lines'] if l['hash'] is None])
for k in ['ln-0010a','ln-0010b','ln-0010c','ln-0011b','ln-0050aab','ln-0050b']:
    print(k,' '.join(w['word'] for w in nw[k])[:60],'|',[l for l in out['lines'] if l['id']==k][0]['content']['words'][:60])
