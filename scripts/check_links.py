import json,sys,hashlib,urllib.request
base=sys.argv[1]; m=json.load(urllib.request.urlopen(base+'/manifest.json'))
bad=0
for f in m['files']:
    url=f['url'].replace(m['base_url'],base)
    r=urllib.request.urlopen(url); b=r.read(); ct=r.headers.get('Content-Type','')
    ok = hashlib.sha256(b).hexdigest()==f['sha256'] and len(b)==f['bytes'] and (f['mime'].split('/')[0] in ct or f['mime'] in ct)
    if f['mime']!='text/html' and 'text/html' in ct: ok=False
    bad+= not ok
    print('OK ' if ok else 'BAD', r.status, ct.ljust(28), f['path'])
print('index', urllib.request.urlopen(base+'/').status, 'bad', bad)
