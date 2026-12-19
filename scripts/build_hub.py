import hashlib, json, os, sys, html, datetime
root, base, fbase = sys.argv[1], sys.argv[2].rstrip('/'), sys.argv[3].rstrip('/')
# path, kind, version, date, description
CAT = [
 ("files/lipsync/v0005/AF_LipSync_v0005.json","Lip sync JSON","v0005","2026-12-19","Current lip sync. Liam ln-0010 fixed: forced closed mouth on M in 'underestimate' and P in 'power', 3-frame closed holds. Other lines same as v0004."),
 ("files/lipsync/v0004/AF_LipSync_v0004.json","Lip sync JSON","v0004","2026-12-19","Previous lip sync. Line 50 split to match Soundtrack Source v0001. ln-0010 closed mouths fail here."),
 ("files/lipsync/v0002/AF_LipSync_v0002.json","Lip sync JSON","v0002","2026-12-18","Earlier lip sync, built from Soundtrack Source v0002."),
 ("files/soundtrack/v0001/AF_SoundtrackSource_v0001.json","Soundtrack Source export (lines, speakers, timings)","v0001","2026-12-18","81 lines with speaker assignments, words and sample timings. No audio inside."),
 ("files/renders/liam-ln0010/v0005/Liam_ln0010_lipsync_v0005.mp4","Test render (MP4, 6.5 s)","v0005","2026-12-19","Liam ln-0010 rendered with lip sync v0005. 960x720, 24 fps. Short test clip only."),
 ("files/renders/liam-ln0010/v0005/Liam_ln0010_MBP_still_sheet_v0005.png","Still sheet (PNG)","v0005","2026-12-19","M, B, P closed-mouth frames for ln-0010 with v0005 cues."),
 ("files/renders/liam-ln0010/v0004/Liam_ln0010_lipsync_test.mp4","Test render (MP4)","v0004","2026-12-19","Liam ln-0010 rendered with v0004 cues, the failing test."),
 ("files/renders/liam-ln0010/v0004/Liam_ln0010_MBP_contact_sheet.png","Still sheet (PNG)","v0004","2026-12-19","Contact sheet showing where v0004 misses the closed mouths."),
 ("files/renders/liam-ln0010/v0004/Liam_ln0010_closed_mouth_timing_note.txt","Note (text)","v0004","2026-12-19","Word-by-word timing note on the v0004 closed-mouth misses and the planned fixes."),
 ("files/tools/storyboard-study/v0.11/Storyboard_Study_v0.11.html","Tool (HTML): Storyboard Study","v0.11","2026-12-19","Latest Storyboard Study build."),
 ("files/tools/storyboard-study/v0.10/Storyboard_Study_v0.10.html","Tool (HTML): Storyboard Study","v0.10","2026-12-19","Previous Storyboard Study build."),
 ("files/tools/sketchbook-studio/v0.5/Sketchbook_Studio_v0_5.html","Tool (HTML): Sketchbook Studio","v0.5","2026-12-18","Sketchbook Studio build."),
 ("files/tools/screenplay-stage/v0.1/Screenplay_Stage_v0.1.html","Tool (HTML): Screenplay Stage","v0.1","2026-12-18","Screenplay Stage build."),
 ("files/tools/soundtrack-source/unnumbered-2026-12-18/Soundtrack_Source_2.html","Tool (HTML): Soundtrack Source","unnumbered (Drive copy '(2)')","2026-12-18","Soundtrack Source build. Has no version number in Drive, kept under its date."),
 ("VERSION_NOTES.md","Version notes","rolling","2026-12-19","What changed in each version, and what is left out of the hub."),
]
MIME = {'.json':'application/json','.mp4':'video/mp4','.png':'image/png','.txt':'text/plain','.html':'text/html','.md':'text/markdown'}
def human(n):
    for u in ['bytes','KB','MB']:
        if n<1024 or u=='MB': return f"{n:.0f} {u}" if u=='bytes' else f"{n:.1f} {u}"
        n/=1024
items=[]
for p,kind,ver,date,desc in CAT:
    fp=os.path.join(root,p); b=open(fp,'rb').read()
    assert len(b) < 25*1024*1024, p
    items.append(dict(path=p,name=os.path.basename(p),kind=kind,version=ver,date=date,bytes=len(b),size=human(len(b)),
        sha256=hashlib.sha256(b).hexdigest(),mime=MIME[os.path.splitext(p)[1]],url=f"{fbase}/{p}",description=desc))
now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
status={"summary":"Lip sync v0005 for Liam line ln-0010 is done.",
 "watch":"A 2-frame mouth opening between 'underestimate' and 'my' (after frame 68, before frame 71) still to check.",
 "pending":"Rhubarb Lip Sync download is waiting on Percy's yes.",
 "next":"Retest the same line, then carry the M/B/P fix to the other lines."}
manifest={"hub":"AF Hub","project":"Almost Friday animation test","base_url":base,"files_base_url":fbase,"github_repo":"https://github.com/percypot/af-hub","updated":now,"status":status,
 "rules":["Curated: not the whole working archive.","No raw or full podcast audio, no zips.","Every version kept in its own folder; files are never overwritten."],
 "files":items}
json.dump(manifest,open(os.path.join(root,'manifest.json'),'w'),indent=2)
e=html.escape
rows=[]
groups=[("Project state","Lip sync JSON|Soundtrack"),("Renders and stills","Test render|Still sheet|Note"),("Tools","Tool"),("Docs","Version notes")]
sec=[]
for title,keys in groups:
    ks=keys.split('|'); g=[i for i in items if any(i['kind'].startswith(k) for k in ks)]
    rs=''.join(f"<tr><td><a href=\"{e(i['url'])}\">{e(i['name'])}</a><div class=d>{e(i['description'])}</div></td><td>{e(i['version'])}</td><td>{e(i['date'])}</td><td>{e(i['size'])}</td></tr>" for i in g)
    sec.append(f"<h2>{e(title)}</h2><table><tr><th>File</th><th>Version</th><th>Date</th><th>Size</th></tr>{rs}</table>")
page=f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AF Hub: Almost Friday animation files</title>
<style>body{{background:#f6f1e4;color:#222;font-family:Georgia,'Times New Roman',serif;max-width:900px;margin:2rem auto;padding:0 1rem;line-height:1.5}}
h1{{font-weight:normal;margin-bottom:.2rem}}h2{{font-weight:normal;border-bottom:1px solid #cbbf9f;margin-top:2rem}}
table{{width:100%;border-collapse:collapse}}td,th{{text-align:left;padding:.45rem .4rem;border-bottom:1px solid #e3dac3;vertical-align:top}}th{{font-weight:normal;color:#6b5f45}}
a{{color:#7a3b12}}.d{{font-size:.88rem;color:#555}}.box{{background:#fffaf0;border:1px solid #d9ccaa;padding:.8rem 1rem}}code{{font-size:.9rem}}</style></head><body>
<h1>AF Hub</h1><p>Curated files for the <em>Almost Friday</em> animation test: an animated short over a podcast skit. Every link below is a direct link to the raw file, served from the <a href="https://github.com/percypot/af-hub">af-hub GitHub repo</a>. Machine-readable list: <a href="{e(base)}/manifest.json">manifest.json</a>.</p>
<div class=box><strong>Status ({now[:10]})</strong><ul><li>{e(status['summary'])}</li><li>To watch: {e(status['watch'])}</li><li>Pending: {e(status['pending'])}</li><li>Next: {e(status['next'])}</li></ul></div>
{''.join(sec)}
<h2>Big audio and video</h2><p>None linked yet. Large media stays on Google Drive and gets linked here only once it has a shareable link. Raw and full podcast audio is never hosted or linked here.</p>
<h2>Versions</h2><p>Each version lives in its own folder (for example <code>files/lipsync/v0005/</code>). New versions are added next to old ones; nothing is overwritten. Each file's SHA-256 is in the manifest.</p>
</body></html>"""
open(os.path.join(root,'index.html'),'w').write(page)
print(len(items),'files; manifest + index written')
