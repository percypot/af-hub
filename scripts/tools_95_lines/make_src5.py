import json,copy,sys
s4=json.load(open(sys.argv[1])); l7=json.load(open(sys.argv[2])); out_p=sys.argv[3]
by4={l['id']:l for l in s4['lines']}; wt=s4['wordTimes']['lines']
out=copy.deepcopy(s4); out['lines']=[]; nw={}
for i,l in enumerate(l7['lines']):
    o=by4.get(l['id'])
    if o and (o['content']['audio']['sampleStart'],o['content']['audio']['sampleEnd'])==(l['start'],l['end']) and o['content']['speaker']==l['speaker']:
        o=copy.deepcopy(o); nw[l['id']]=wt[l['id']]
    else:
        base=l['id'][:7]
        o={'id':l['id'],'content':{'speaker':l['speaker'],'words':' '.join(w['word'] for w in l['words']),'audio':{'sampleStart':l['start'],'sampleEnd':l['end'],'cuts':[]}},
           'hash':None,'splitFrom':base,'derived':{'start':round(l['start']/48000,3),'end':round(l['end']/48000,3),'wordTimesRef':'#/wordTimes/lines/'+l['id']},'order':{'index':0,'state':'black_solid'}}
        nw[l['id']]=[{'word':w['word'],'sampleStart':w['start'],'sampleEnd':w['end'],'conf':None} for w in l['words'] if not w['word'].startswith('(')]
    o['order']['index']=i; out['lines'].append(o)
out['wordTimes']['lines']=nw
out['source']['version']=5
out['revisionNotes']=('v0005 (2026-12-19): v0004 with ln-0011 split by Percy\'s ear into ln-0011a LIAM scream (62.7-66.7 s), ln-0011b WILL (to 68.97 s), '
  'ln-0011c LIAM "what" (to 69.99 s), ln-0011d WILL (to 72.6 s) and ln-0011e LIAM (to 74.9 s); Percy marked 70.2 and 72.68 s, and those cuts sit at the edge of the nearest silence. '
  '98 lines, same ids, speakers and times as AF_LipSync_v0007. New split lines have hash null (it needs the real audio) and splitFrom.')
json.dump(out,open(out_p,'w'),indent=1)
a=[(l['id'],l['speaker'],l['start'],l['end']) for l in l7['lines']]; b=[(l['id'],l['content']['speaker'],l['content']['audio']['sampleStart'],l['content']['audio']['sampleEnd']) for l in out['lines']]
print('lines',len(b),'ids, speakers and times match lip sync v7:',a==b)
print('null hash',[l['id'] for l in out['lines'] if l['hash'] is None])
