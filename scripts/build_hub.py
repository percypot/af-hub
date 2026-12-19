import hashlib, json, os, sys, html, datetime, urllib.parse
root, base, fbase = sys.argv[1], sys.argv[2].rstrip('/'), sys.argv[3].rstrip('/')
MIME={'.json':'application/json','.mp4':'video/mp4','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.gif':'image/gif','.webp':'image/webp','.txt':'text/plain','.html':'text/html','.md':'text/markdown','.js':'text/javascript','.css':'text/css','.py':'text/x-python','.sh':'text/x-shellscript','.bat':'text/plain','.docx':'application/vnd.openxmlformats-officedocument.wordprocessingml.document'}
# (prefix, section, kind, version, date, description)
GROUPS=[
 ("files/lipsync/v0009/","Project state","Lip sync JSON","v0009","2026-12-19","Current lip sync. As v0008, with Will's 'yes' (old ln-0012) joined into his line 13; ln-0012 retired. 97 lines."),
 ("files/lipsync/v0008/","Project state","Lip sync JSON","v0008","2026-12-19","Previous lip sync. As v0007, with line 12 ('yes') moved from Liam to Will by Percy's ear. 98 lines."),
 ("files/lipsync/v0007/","Project state","Lip sync JSON","v0007","2026-12-19","Previous lip sync. As v0006, plus line 11 split by Percy's ear into Liam's scream, Will, Liam's 'what', Will, Liam (ln-0011a to e), and ln-0071 trimmed to match the Source. 98 lines."),
 ("files/lipsync/v0006/","Project state","Lip sync JSON","v0006","2026-12-19","Previous lip sync. Closed-mouth rule on every line, Liam and Will: every M/B/P word closes for at least 3 frames, flutters merged. ln-0010 split (Will / Liam / Will) and ln-0011 split (Liam's scream / Will). 95 lines."),
 ("files/lipsync/v0005/","Project state","Lip sync JSON","v0005","2026-12-19","Previous lip sync. Liam ln-0010 fixed: forced closed mouth on M in 'underestimate' and P in 'power', 3-frame closed holds. Other lines same as v0004."),
 ("files/lipsync/v0004/","Project state","Lip sync JSON","v0004","2026-12-19","Previous lip sync. Line 50 split to match Soundtrack Source v0001. ln-0010 closed mouths fail here."),
 ("files/lipsync/v0002/","Project state","Lip sync JSON","v0002","2026-12-18","Earlier lip sync, built from Soundtrack Source v0002."),
 ("files/soundtrack/v0007/","Project state","Soundtrack Source export","v0007","2026-12-19","Current Source export, matching lip sync v0009 line for line: v0006 with the 'yes' joined into line 13. 97 lines. No audio inside."),
 ("files/soundtrack/v0006/","Project state","Soundtrack Source export","v0006","2026-12-19","Previous Source export, matching lip sync v0008 line for line: v0005 with line 12 as Will. 98 lines. No audio inside."),
 ("files/soundtrack/v0005/","Project state","Soundtrack Source export","v0005","2026-12-19","Previous Source export, matching lip sync v0007 line for line: 98 lines, v0004 with line 11 split by Percy's ear into five pieces. New split lines have no audio hash. No audio inside."),
 ("files/soundtrack/v0004/","Project state","Soundtrack Source export","v0004","2026-12-19","Previous Source export, matching lip sync v0006: 95 lines with the ln-0010, ln-0011, ln-0018 and ln-0050 splits. Built from the newer v0002 export, so it keeps word times and the real audio hashes for ln-0018a-i. New split lines have no audio hash. No audio inside."),
 ("files/soundtrack/v0003/","Project state","Soundtrack Source export","v0003","2026-12-19","Superseded by v0004 the same day: built from the older v0001, so it lacks word times and the ln-0018 hashes. Same 95 line ids and speakers."),
 ("files/soundtrack/v0001/","Project state","Soundtrack Source export","v0001","2026-12-18","81 lines with speaker assignments, words and sample timings. No audio inside."),
 ("files/context/project-state/director-review-v10/","Project state","Director Review project save","V10","2026-12-18","Saved project state from Director Review V10 (turns, beats, acts). Load into the V10 build."),
 ("files/renders/liam-ln0010/v0005/","Renders and stills","Liam ln-0010 test","v0005","2026-12-19","Liam ln-0010 rendered with lip sync v0005, and its M/B/P still sheet."),
 ("files/renders/liam-ln0010/v0004/","Renders and stills","Liam ln-0010 test","v0004","2026-12-19","The failing v0004 test: render, contact sheet and timing note."),
 ("files/art/locked-characters/liam/v06/","Locked character art","Liam (locked look)","v06","2026-12-19","Current locked Liam, with the AF cap: the bust, the cap from five angles, and two mouth sheets (front and angled, shapes A to H and X). Percy confirmed this set on 2026-12-19. The mouth sheets are locked shapes but lean happy, so they need a neutral redraw. Same images as in the round 3 kit."),
 ("files/art/locked-characters/liam/v05/","Locked character art","Liam (outdated look)","v05","2026-12-18","OUTDATED, replaced by v06: this Liam wears the old HAT logo cap. Kept for the record only; don't use it for new art."),
 ("files/art/locked-characters/will/v01/","Locked character art","Will (locked look)","v01","2026-12-18","Locked Will full body."),
 ("files/art/image-rounds/round3-kit/","Image rounds","Round 3 kit","round 3","2026-12-18","Round 3 kit: character turnarounds and poses, mouth sheets A-X, eyes, hands, props, sets."),
 ("files/art/image-rounds/round2-star-wars-cutaways/","Image rounds","Round 2 cutaways","round 2","2026-12-18","Round 2: Star Wars cutaway shots (unzipped)."),
 ("files/art/image-rounds/round1-all-shots/","Image rounds","Round 1 shots","round 1","2026-12-18","Round 1: all storyboard shots by beat and shot number, plus the V10 project file (unzipped)."),
 ("files/art/boards/","Image rounds","Planning board","2026-12-18","2026-12-18","One-page boards: the pipeline and the plan."),
 ("files/tools/storyboard-study/v0.15/","Tools and builds","Storyboard Study","v0.15","2026-12-19","Latest Storyboard Study: 97 lines from Soundtrack Source v0007. Shots on the old line 12, and shots made for line 13 before the yes joined it, are marked 'line changed'."),
 ("files/tools/storyboard-study/v0.14/","Tools and builds","Storyboard Study","v0.14","2026-12-19","Previous Storyboard Study: 98 lines from Soundtrack Source v0006, line 12 as Will. Shots made while line 12 was Liam\'s are marked \'line changed\'."),
 ("files/tools/storyboard-study/v0.13/","Tools and builds","Storyboard Study","v0.13","2026-12-19","Previous Storyboard Study: 98 lines from Soundtrack Source v0005. Shots made for the old lines 10, 11 and 50 move to a piece and are marked 'line changed'."),
 ("files/tools/storyboard-study/v0.12/","Tools and builds","Storyboard Study","v0.12","2026-12-19","Previous Storyboard Study: 95 lines from Soundtrack Source v0004. Shots made for the old lines 10, 11 and 50 move to a piece and are marked 'line changed'."),
 ("files/tools/storyboard-study/v0.11/","Tools and builds","Storyboard Study","v0.11","2026-12-19","Previous Storyboard Study build (89 lines)."),
 ("files/tools/storyboard-study/v0.10/","Tools and builds","Storyboard Study","v0.10","2026-12-19","Previous Storyboard Study build."),
 ("files/tools/sketchbook-studio/v0.9/","Tools and builds","Sketchbook Studio","v0.9","2026-12-19","Latest Sketchbook Studio: lip sync v0009 built in, 97 lines."),
 ("files/tools/sketchbook-studio/v0.8/","Tools and builds","Sketchbook Studio","v0.8","2026-12-19","Previous Sketchbook Studio: lip sync v0008 built in, 98 lines."),
 ("files/tools/sketchbook-studio/v0.7/","Tools and builds","Sketchbook Studio","v0.7","2026-12-19","Previous Sketchbook Studio: lip sync v0007 built in, 98 lines."),
 ("files/tools/sketchbook-studio/v0.6/","Tools and builds","Sketchbook Studio","v0.6","2026-12-19","Previous Sketchbook Studio: lip sync v0006 built in, 95 lines."),
 ("files/tools/sketchbook-studio/v0.5/","Tools and builds","Sketchbook Studio","v0.5","2026-12-18","Previous Sketchbook Studio build (89 lines, lip sync v0002)."),
 ("files/tools/screenplay-stage/v0.5/","Tools and builds","Screenplay Stage","v0.5","2026-12-19","Latest Screenplay Stage: 97 lines from Soundtrack Source v0007."),
 ("files/tools/screenplay-stage/v0.4/","Tools and builds","Screenplay Stage","v0.4","2026-12-19","Previous Screenplay Stage: 98 lines from Soundtrack Source v0006, line 12 as Will."),
 ("files/tools/screenplay-stage/v0.3/","Tools and builds","Screenplay Stage","v0.3","2026-12-19","Previous Screenplay Stage: 98 lines from Soundtrack Source v0005, labelled by line ID (10a, 10b...). Saved shots on split lines move to a piece with a note."),
 ("files/tools/screenplay-stage/v0.2/","Tools and builds","Screenplay Stage","v0.2","2026-12-19","Previous Screenplay Stage: 95 lines from Soundtrack Source v0004, labelled by line ID (10a, 10b...). Saved shots on split lines move to a piece with a note."),
 ("files/tools/screenplay-stage/v0.1/","Tools and builds","Screenplay Stage","v0.1","2026-12-18","Previous Screenplay Stage build (81 lines)."),
 ("files/tools/soundtrack-source/v6/","Tools and builds","Soundtrack Source","v6","2026-12-19","Latest Soundtrack Source: 97 lines matching Source export v0007. New: switch any line's speaker and join any line with the next one, both undoable, saved in the browser and written into the export."),
 ("files/tools/soundtrack-source/v5/","Tools and builds","Soundtrack Source","v5","2026-12-19","Previous Soundtrack Source: 98 lines matching Source export v0006, line 12 as Will. Saved trims carry over from earlier versions except on split or retimed lines."),
 ("files/tools/soundtrack-source/v4/","Tools and builds","Soundtrack Source","v4","2026-12-19","Previous Soundtrack Source: 98 lines matching Source export v0005. Saved trims and cuts from the 95-line or 81-line version carry over, except on lines that are now split or retimed."),
 ("files/tools/soundtrack-source/v3/","Tools and builds","Soundtrack Source","v3","2026-12-19","Previous Soundtrack Source: 95 lines matching Source export v0004. Saved trims and cuts from the 81-line version carry over, except on lines that are now split."),
 ("files/tools/soundtrack-source/","Tools and builds","Soundtrack Source","unnumbered","2026-12-18","Previous Soundtrack Source build (Drive copy '(2)', no version number, 81 lines)."),
 ("files/builds/director-review/v10/","Tools and builds","Director Review","V10","2026-12-18","Director Review V10. Drive held two V10 files with different names; both kept."),
 ("files/builds/production-studio/v3-starter/","Tools and builds","AF Production Studio","V3 starter","2026-12-18","Production Studio V3 starter, unzipped. Needs its local Python server for full use; see its README.md. Its locked-art/liam_v05_bust.png is OUTDATED (old HAT cap); the current Liam is locked-characters/liam/v06."),
 ("files/context/script/","Context","Working script","2026-12-18","2026-12-18","Working dialogue review of the sketch (runtime about 6:44)."),
 ("files/context/prompts/round2/","Context","Gemini prompts","round 2","2026-12-18","Prompts used for the round 2 kit images, with the locked-look rules."),
 ("VERSION_NOTES.md","Context","Version notes","rolling","2026-12-19","What changed in each version, and what is left out of the hub."),
]
def human(n):
    return f"{n} bytes" if n<1024 else (f"{n/1024:.1f} KB" if n<1024*1024 else f"{n/1048576:.1f} MB")
paths=[]
for dp,dn,fn in os.walk(os.path.join(root,'files')):
    dn.sort()
    for f in sorted(fn): paths.append(os.path.relpath(os.path.join(dp,f),root))
paths.append('VERSION_NOTES.md')
items=[]
for p in paths:
    g=next((g for g in GROUPS if p.startswith(g[0])),None)
    assert g, p
    b=open(os.path.join(root,p),'rb').read(); assert len(b)<25*1024*1024,p
    q=urllib.parse.quote(p)
    ext=os.path.splitext(p)[1].lower()
    it=dict(path=p,name=os.path.basename(p),section=g[1],group=g[2],version=g[3],date=g[4],bytes=len(b),size=human(len(b)),
        sha256=hashlib.sha256(b).hexdigest(),mime=MIME.get(ext,'application/octet-stream'),url=f"{fbase}/{q}",description=g[5])
    if ext=='.html': it['open_url']=f"{base}/{q}"
    items.append(it)
now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
status={"summary":"Lip sync v0009 and Soundtrack Source v0007 share the same 97 lines: line 11 split by Percy's ear, and Will's 'yes' joined into his line 13. All four tools match, and Soundtrack Source v6 can now switch speakers and join lines.",
 "watch":"Not rendered yet. Will comes back at 69.99 s in line 11 where Percy heard about 70.2 s, about 5 frames apart: worth a listen on the first render.",
 "pending":"Codex's test render on the laptop.",
 "next":"Render a test line from v0009 and watch it."}
manifest={"hub":"AF Hub","project":"Almost Friday animation test","base_url":base,"files_base_url":fbase,
 "github_repo":"https://github.com/percypot/af-hub","updated":now,"status":status,
 "how_to_read":"Every entry's url is a direct raw download. HTML tools also have open_url, which opens them as a working page.",
 "rules":["Curated: not the whole working archive.","No raw or full podcast audio, no zips.","Every version kept in its own folder; files are never overwritten."],
 "file_count":len(items),"files":items}
json.dump(manifest,open(os.path.join(root,'manifest.json'),'w'),indent=1)
e=html.escape
secs=["Project state","Locked character art","Renders and stills","Tools and builds","Image rounds","Context"]
out=[]
for s in secs:
    gs=[g for g in GROUPS if g[1]==s]
    rows=[]
    for g in gs:
        its=[i for i in items if i['path'].startswith(g[0])]
        if not its: continue
        def link(i):
            extra=f' <a class=o href="{e(i["open_url"])}">open as page</a>' if 'open_url' in i else ''
            return f'<li><a href="{e(i["url"])}">{e(i["name"])}</a> <span class=d>{e(i["size"])}</span>{extra}</li>'
        lst=''.join(link(i) for i in its)
        tot=human(sum(i['bytes'] for i in its))
        body=f"<ul>{lst}</ul>" if len(its)<=6 else f"<details><summary>{len(its)} files, {tot}</summary><ul>{lst}</ul></details>"
        rows.append(f"<tr><td><strong>{e(g[2])}</strong> <span class=v>{e(g[3])}</span><div class=d>{e(g[5])} ({e(g[4])})</div>{body}</td></tr>")
    out.append(f"<h2>{e(s)}</h2><table>{''.join(rows)}</table>")
page=f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AF Hub: Almost Friday animation files</title>
<style>body{{background:#f6f1e4;color:#222;font-family:Georgia,'Times New Roman',serif;max-width:900px;margin:2rem auto;padding:0 1rem;line-height:1.5}}
h1{{font-weight:normal;margin-bottom:.2rem}}h2{{font-weight:normal;border-bottom:1px solid #cbbf9f;margin-top:2rem}}
table{{width:100%;border-collapse:collapse}}td{{padding:.5rem .4rem;border-bottom:1px solid #e3dac3;vertical-align:top}}
ul{{margin:.3rem 0;padding-left:1.2rem}}li{{margin:.1rem 0}}a{{color:#7a3b12}}a.o{{font-size:.85rem}}.d{{font-size:.88rem;color:#555}}.v{{color:#6b5f45}}
.box{{background:#fffaf0;border:1px solid #d9ccaa;padding:.8rem 1rem}}code{{font-size:.9rem}}summary{{cursor:pointer;color:#6b5f45}}</style></head><body>
<h1>AF Hub</h1><p>Curated files for the <em>Almost Friday</em> animation test: an animated short over a podcast skit. {len(items)} files. Each file link is a direct raw download from the <a href="https://github.com/percypot/af-hub">af-hub GitHub repo</a>; HTML tools also have an "open as page" link. Machine-readable list: <a href="{e(base)}/manifest.json">manifest.json</a>.</p>
<div class=box><strong>Status ({now[:10]})</strong><ul><li>{e(status['summary'])}</li><li>To watch: {e(status['watch'])}</li><li>Pending: {e(status['pending'])}</li><li>Next: {e(status['next'])}</li></ul></div>
{''.join(out)}
<h2>Big audio and video</h2><p>None linked yet. Large media stays on Google Drive and gets linked here only once it has a shareable link. Raw and full podcast audio is never hosted or linked here.</p>
<h2>Versions</h2><p>Each version lives in its own folder (for example <code>files/lipsync/v0005/</code>). New versions are added next to old ones; nothing is overwritten. Each file's SHA-256 is in the manifest.</p>
</body></html>"""
open(os.path.join(root,'index.html'),'w').write(page)
print(len(items),'files; manifest',os.path.getsize(os.path.join(root,'manifest.json')),'index',len(page))
