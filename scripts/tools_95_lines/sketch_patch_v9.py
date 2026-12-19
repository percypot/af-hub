import json,sys
inp,lsfile,out=sys.argv[1:4]
s=open(inp).read()
a=s.find('<script id="lipsync" type="application/json">')+len('<script id="lipsync" type="application/json">'); b=s.find('</script>',a)
v6=json.load(open(lsfile))
s=s[:a]+json.dumps(v6,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+s[b:]
def sub(x,y,n=1):
    global s
    assert s.count(x)==n,(x,s.count(x)); s=s.replace(x,y)
sub("'AF_LipSync_v0002.json (built in)'","'AF_LipSync_v0009.json (built in)'",3)
sub("LS_KEY='af-studio-lipsync-v1'","LS_KEY='af-studio-lipsync-v5'")
sub("/^ln-0*(\\d+)([a-z]?)$/","/^ln-0*(\\d+)([a-z]*)$/")
sub("const NOTES={'ln-0018b':NOTE18,","const NOTE10='Split by ear (Percy, 19 Dec): Will says this part.';const NOTES={'ln-0010a':NOTE10,'ln-0010c':NOTE10,'ln-0011a':'Liam\\u2019s scream, split off line 11 by ear (Percy: it ends at 66.7 s).','ln-0011c':'Liam\\u2019s what, split by ear.','ln-0011e':'Liam, split by ear.','ln-0018b':NOTE18,")
sub("<title>Sketchbook Studio v0.5</title>","<title>Sketchbook Studio v0.9</title>")
sub('<p class="ver">v0.5 · line 18 split by ear, so Will talks on his own bits</p>','<p class="ver">v0.9 · lip sync v0009: closed mouths on every M, B and P, and lines 10, 11, 18 and 50 split so each host talks on his own bits</p>')
sub("Old line 18 is now nine short lines, 18a to 18i, split by ear at Will's four cut-ins. Every other line keeps its Source number.",
    "97 lines. Old line 18 is now nine short lines, 18a to 18i, split by ear at Will's four cut-ins. Line 10 is now 10a to 10c (Will, Liam, Will), line 11 is 11a to 11e (Liam's scream, Will, Liam's what, Will, Liam), and line 50 is 50aaa to 50b. Will's yes (old line 12) is joined into line 13. Every other line keeps its Source number.")
open(out,'w').write(s); print('ok')
