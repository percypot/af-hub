"""AF Studio local server. Run on loopback only. No model weights bundled."""
import base64, json, os, pathlib, tempfile, time, subprocess, mimetypes, uuid, webbrowser, argparse, threading, io, zipfile
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import cv2, numpy as np, requests, imageio_ffmpeg
ROOT=pathlib.Path(__file__).resolve().parent
W,H=960,540
COMFY='http://127.0.0.1:8188'

def decode(s):
    if not isinstance(s,str) or not s.startswith('data:') or ',' not in s: raise ValueError('Expected a data URI')
    return base64.b64decode(s.split(',',1)[1],validate=True)
def uri(raw,mime): return 'data:'+mime+';base64,'+base64.b64encode(raw).decode('ascii')
def img(s):
    x=cv2.imdecode(np.frombuffer(decode(s),np.uint8),cv2.IMREAD_COLOR)
    if x is None: raise ValueError('Invalid image')
    if x.shape[:2]!=(H,W): raise ValueError('Images must be 960 × 540. Import and normalize them in Studio first.')
    return x
def png(x):
    ok,b=cv2.imencode('.png',x)
    if not ok: raise ValueError('Image encoding failed')
    return uri(b.tobytes(),'image/png')
def flow(a,b):
    aa=cv2.cvtColor(cv2.resize(a,(W//2,H//2)),cv2.COLOR_BGR2GRAY)
    bb=cv2.cvtColor(cv2.resize(b,(W//2,H//2)),cv2.COLOR_BGR2GRAY)
    f=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    f.setUseSpatialPropagation(True)
    f1=cv2.resize(f.calc(aa,bb,None),(W,H))*2
    f2=cv2.resize(f.calc(bb,aa,None),(W,H))*2
    return f1,f2
X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def tween(a,b,t,flows=None):
    if t<=0: return a
    if t>=1: return b
    if np.array_equal(a,b): return a
    f,g=flows if flows is not None else flow(a,b)
    aw=cv2.remap(a,X-t*f[:,:,0],Y-t*f[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    bw=cv2.remap(b,X-(1-t)*g[:,:,0],Y-(1-t)*g[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(aw,1-t,bw,t,0)
def intervals(d):
    a,b=img(d['start']),img(d['end']); times=d['times']
    if not isinstance(times,list) or len(times)>20 or any(not 0<float(t)<1 for t in times): raise ValueError('Up to 20 interior fractions required')
    f=flow(a,b) if not np.array_equal(a,b) else None
    return {'frames':[png(tween(a,b,float(t),f)) for t in times]}
def transfer(d):
    a,b=img(d['start']),img(d['end']); seeds=d['seeds']
    if not isinstance(seeds,list) or len(seeds)>300:raise ValueError('Too many colour seed points')
    f,_=flow(a,b) if not np.array_equal(a,b) else (np.zeros((H,W,2),np.float32),None)
    out=[]
    for s in seeds:
        x,y=int(s['x']),int(s['y'])
        if not 0<=x<W or not 0<=y<H:continue
        dx,dy=f[y,x];xx=int(np.clip(round(x+float(dx)),0,W-1));yy=int(np.clip(round(y+float(dy)),0,H-1))
        out.append({**s,'x':xx,'y':yy})
    return {'seeds':out}

def job_package(d):
    # No remote submission: package source images, prompts and timing for manual rendering.
    buffer=io.BytesIO(); manifest={k:v for k,v in d.items() if k!='inputs'};manifest['files']={}
    with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('PROMPT.txt',str(d.get('prompt','')))
        for token,value in d.get('inputs',{}).items():
            name=''.join(c for c in token if c.isalnum() or c=='_').lower()+'.png'
            im=cv2.imdecode(np.frombuffer(decode(value),np.uint8),cv2.IMREAD_UNCHANGED)
            if im is None:raise ValueError('Invalid input image')
            ok,raw=cv2.imencode('.png',im)
            if not ok:raise ValueError('Could not encode input')
            z.writestr(name,raw.tobytes());manifest['files'][token]=name
        z.writestr('manifest.json',json.dumps(manifest,indent=2))
    return {'zip':uri(buffer.getvalue(),'application/zip')}

def motion(d):
    frames=d['frames']; dur=float(d['duration']); fps=int(d['fps']); mode=d.get('mode','motion'); easing=d.get('easing','linear')
    if not 0.25<=dur<=30 or fps not in (12,24,30) or len(frames)<2 or len(frames)>22: raise ValueError('Duration 0.25–30 s; 2–22 anchors; 12, 24 or 30 fps')
    if mode not in ('motion','hold','cut'): raise ValueError('Invalid transition')
    times=[float(f['t']) for f in frames]
    if times[0]!=0 or times[-1]!=1 or any(a>=b for a,b in zip(times,times[1:])): raise ValueError('Anchor times must be strictly increasing from 0 to 1')
    # Snap anchors to discrete video frames; reject collisions rather than dropping an approved anchor.
    n=max(2,round(dur*fps)); indices=[round(t*(n-1)) for t in times]
    if any(a>=b for a,b in zip(indices,indices[1:])): raise ValueError('Too many anchors for duration/FPS; increase FPS or duration')
    ims=[img(f['image']) for f in frames]
    with tempfile.TemporaryDirectory() as td:
        td=pathlib.Path(td); silent=td/'silent.mp4'; final=td/'final.mp4'; ff=imageio_ffmpeg.get_ffmpeg_exe()
        args=[ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(silent)]
        proc=subprocess.Popen(args,stdin=subprocess.PIPE,stderr=subprocess.PIPE); seg=0; cache={}
        try:
            for i in range(n):
                while seg+1<len(indices)-1 and i>indices[seg+1]: seg+=1
                if i==indices[seg]: x=ims[seg]
                elif i==indices[seg+1]: x=ims[seg+1]
                elif mode in ('cut','hold'): x=ims[seg]
                else:
                    t=(i-indices[seg])/(indices[seg+1]-indices[seg]); t=t*t*(3-2*t) if easing=='ease' else t
                    if seg not in cache: cache={seg:flow(ims[seg],ims[seg+1])}
                    x=tween(ims[seg],ims[seg+1],t,cache[seg])
                proc.stdin.write(np.ascontiguousarray(x).tobytes())
            proc.stdin.close(); err=proc.stderr.read(); rc=proc.wait()
            if rc: raise RuntimeError(err.decode(errors='replace')[-1000:])
        finally:
            if proc.poll() is None: proc.kill();proc.wait()
        result=silent
        if d.get('audio'):
            af=td/'audio';af.write_bytes(decode(d['audio'])); offset=float(d.get('audioOffset',0))
            if not 0<=offset<=36000: raise ValueError('Invalid audio offset')
            cmd=[ff,'-hide_banner','-loglevel','error','-y','-i',str(silent),'-ss',str(offset),'-i',str(af),'-map','0:v:0','-map','1:a:0','-af','apad','-t',str(n/fps),'-c:v','copy','-c:a','aac','-movflags','+faststart',str(final)]
            p=subprocess.run(cmd,capture_output=True,timeout=90)
            if p.returncode: raise ValueError('Audio mux failed: '+p.stderr.decode(errors='replace')[-500:])
            result=final
        return {'video':uri(result.read_bytes(),'video/mp4'),'frames':n,'duration':n/fps,'anchorIndices':indices}

def encode_frames(d):
    images=d.get('images',[]); fps=int(d['fps'])
    if fps not in (12,24,30) or not 2<=len(images)<=360: raise ValueError('2–360 frames at 12, 24 or 30 fps required')
    with tempfile.TemporaryDirectory() as td:
        td=pathlib.Path(td); silent=td/'silent.mp4'; final=td/'final.mp4'; ff=imageio_ffmpeg.get_ffmpeg_exe()
        args=[ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(silent)]
        proc=subprocess.Popen(args,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            for source in images: proc.stdin.write(np.ascontiguousarray(img(source)).tobytes())
            proc.stdin.close(); err=proc.stderr.read(); rc=proc.wait()
            if rc: raise RuntimeError(err.decode(errors='replace')[-1000:])
        finally:
            if proc.poll() is None: proc.kill(); proc.wait()
        result=silent
        if d.get('audio'):
            af=td/'audio'; af.write_bytes(decode(d['audio'])); offset=float(d.get('audioOffset',0))
            if not 0<=offset<=36000: raise ValueError('Invalid audio offset')
            p=subprocess.run([ff,'-hide_banner','-loglevel','error','-y','-i',str(silent),'-ss',str(offset),'-i',str(af),'-map','0:v:0','-map','1:a:0','-af','apad','-t',str(len(images)/fps),'-c:v','copy','-c:a','aac','-movflags','+faststart',str(final)],capture_output=True,timeout=90)
            if p.returncode: raise ValueError('Audio mux failed: '+p.stderr.decode(errors='replace')[-500:])
            result=final
        return {'video':uri(result.read_bytes(),'video/mp4'),'frames':len(images),'duration':len(images)/fps}

def check_comfy(d):
    try:
        sess=requests.Session();sess.trust_env=False;r=sess.get(COMFY+'/system_stats',timeout=3);r.raise_for_status();return {'connected':True}
    except Exception as e:return {'connected':False,'errorMessage':str(e)[:250]}

def assemble(d):
    clips=d.get('clips',[]);fps=int(d.get('fps',24))
    if not 1<=len(clips)<=80 or fps not in (12,24,30):raise ValueError('1–80 clips and valid frame rate required')
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory() as folder:
        td=pathlib.Path(folder); paths=[];duration=0
        for i,c in enumerate(clips):
            src=td/f'in{i}.mp4';src.write_bytes(decode(c));dst=td/f'clip{i}.mp4'
            run=subprocess.run([ff,'-hide_banner','-loglevel','error','-y','-i',str(src),'-map','0:v:0','-an','-vf',f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps={fps}','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p',str(dst)],capture_output=True,timeout=90)
            if run.returncode:raise ValueError('Invalid input clip '+str(i+1)+': '+run.stderr.decode(errors='replace')[-350:])
            cap=cv2.VideoCapture(str(dst));duration+=cap.get(cv2.CAP_PROP_FRAME_COUNT)/fps;cap.release();paths.append(dst)
        manifest=td/'list.txt';manifest.write_text(''.join(f"file '{p.name}'\n" for p in paths));out=td/'sequence.mp4'
        r=subprocess.run([ff,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(manifest),'-c','copy','-movflags','+faststart',str(out)],capture_output=True,timeout=90)
        if r.returncode:raise ValueError('Sequence failed: '+r.stderr.decode(errors='replace')[-350:])
        return {'video':uri(out.read_bytes(),'video/mp4'),'duration':duration,'clips':len(clips)}

def comfy(d):
    workflow=d.get('workflow'); inputs=d.get('inputs',{}); prompt=str(d.get('prompt','')); node=str(d.get('node','')).strip(); kind=d.get('kind','image')
    if not isinstance(workflow,dict) or not workflow or not all(isinstance(v,dict) and 'class_type' in v and 'inputs' in v for v in workflow.values()): raise ValueError('Supply a ComfyUI API-format workflow, not the editor graph')
    if kind not in ('image','video'): raise ValueError('Invalid output kind')
    session=requests.Session(); session.trust_env=False
    mapping={'@PROMPT@':prompt,'@T@':float(d.get('t',0.5)),'@DURATION@':float(d.get('duration',3)),'@FPS@':int(d.get('fps',24))}
    # Upload only image tokens actually present in the supplied graph.
    raw=json.dumps(workflow)
    for token,value in inputs.items():
        if token not in raw: continue
        data=decode(value); image=cv2.imdecode(np.frombuffer(data,np.uint8),cv2.IMREAD_UNCHANGED)
        if image is None: raise ValueError('Invalid ComfyUI input image')
        ok,buf=cv2.imencode('.png',image)
        if not ok: raise ValueError('Could not encode workflow input')
        r=session.post(COMFY+'/upload/image',files={'image':('af-'+uuid.uuid4().hex+'.png',buf.tobytes(),'image/png')},data={'overwrite':'false'},timeout=45);r.raise_for_status(); q=r.json();mapping[token]=(q.get('subfolder','')+'/' if q.get('subfolder') else '')+q['name']
    def replace(v):
        if isinstance(v,str):
            if v in mapping:return mapping[v]
            for k,val in mapping.items(): v=v.replace(k,str(val))
            return v
        if isinstance(v,list):return [replace(x) for x in v]
        if isinstance(v,dict):return {k:replace(x) for k,x in v.items()}
        return v
    graph=replace(workflow)
    import re
    unresolved=re.findall(r'@(?:START|END|MASK|REF\d+|FRAME_\d+)@',json.dumps(graph))
    if unresolved: raise ValueError('Missing workflow inputs: '+', '.join(sorted(set(unresolved))))
    r=session.post(COMFY+'/prompt',json={'prompt':graph,'client_id':str(uuid.uuid4())},timeout=45)
    if not r.ok: raise ValueError('ComfyUI rejected workflow: '+r.text[:1200])
    pid=r.json()['prompt_id']; deadline=time.monotonic()+600
    while time.monotonic()<deadline:
        h=session.get(COMFY+'/history/'+pid,timeout=30);h.raise_for_status(); item=h.json().get(pid)
        if item:
            if item.get('status',{}).get('status_str')=='error': raise ValueError('ComfyUI execution failed: '+str(item.get('status'))[-1200:])
            found=[]
            for nid,o in item.get('outputs',{}).items():
                if node and nid!=node: continue
                for vals in o.values():
                    if isinstance(vals,list):
                        for v in vals:
                            if not isinstance(v,dict) or 'filename' not in v:continue
                            ext=pathlib.Path(v['filename']).suffix.lower()
                            if (kind=='image' and ext in ('.png','.jpg','.jpeg','.webp')) or (kind=='video' and ext in ('.mp4','.webm','.mov')):found.append(v)
            if not found: raise ValueError('Workflow returned no matching saved output. Set the output node ID and use SaveImage or video output.')
            v=found[-1]; q=session.get(COMFY+'/view',params={k:v.get(k,'') for k in ('filename','subfolder','type')},timeout=120);q.raise_for_status()
            mime=mimetypes.guess_type(v['filename'])[0] or 'application/octet-stream';return {'result':uri(q.content,mime),'filename':v['filename'],'prompt_id':pid}
        time.sleep(1)
    raise TimeoutError('ComfyUI timed out; job may still be running in ComfyUI.')

def openai_image(d):
    """Optional billable image editing. API key is request-only or supplied in local env."""
    key=str(d.get('key') or os.environ.get('OPENAI_API_KEY') or '').strip()
    if not key:raise ValueError('No OpenAI API key configured. Add one in Engine setup (session only).')
    if not d.get('confirmed'):raise ValueError('Cloud generation requires explicit cost and upload confirmation.')
    inputs=d['inputs']; kind=d.get('stage'); ordered=['@START@']+(['@END@'] if '@END@' in inputs else [])+[k for k in inputs if k.startswith('@REF')]
    files=[]
    def encode(im):
        ok,b=cv2.imencode('.png',im)
        if not ok:raise ValueError('Could not encode input')
        return b.tobytes()
    def pad(im):
        im=cv2.resize(im,(1536,864),interpolation=cv2.INTER_CUBIC)
        return cv2.copyMakeBorder(im,80,80,0,0,cv2.BORDER_CONSTANT,value=(255,255,255))
    for i,k in enumerate(ordered):
        im=cv2.imdecode(np.frombuffer(decode(inputs[k]),np.uint8),cv2.IMREAD_COLOR)
        if im is None:raise ValueError('Invalid image')
        if k in ('@START@','@END@'):im=pad(im)
        files.append(('image[]',(f'input-{i}.png',encode(im),'image/png')))
    if '@MASK@' in inputs and kind=='enhance':
        m=cv2.imdecode(np.frombuffer(decode(inputs['@MASK@']),np.uint8),cv2.IMREAD_GRAYSCALE)
        if m is None or m.shape!=(H,W):raise ValueError('Invalid selection mask')
        mask=np.zeros((1024,1536,4),np.uint8);mask[:,:,3]=255
        mask[80:944,:,3]=255-cv2.resize(m,(1536,864),interpolation=cv2.INTER_NEAREST)
        files.append(('mask',('mask.png',encode(mask),'image/png')))
    prompt=str(d['prompt'])+' Keep the source 16:9 image in its central 1536 by 864 rectangle, with the top and bottom 80 pixels white. Do not crop, stretch, or shift the image area. The first image is the storyboard to edit; reference sheets are style guidance, not layouts.'
    if kind=='intervals':prompt+=' The first two images are chronological start/end anchors. Generate exactly the pose at '+str(d.get('t',.5))+' of the interval; not a collage.'
    q=requests.post('https://api.openai.com/v1/images/edits',headers={'Authorization':'Bearer '+key},data={'model':'gpt-image-1.5','size':'1536x1024','quality':d.get('quality','medium'),'input_fidelity':'high','n':'1','output_format':'png','prompt':prompt},files=files,timeout=300)
    if not q.ok:raise ValueError('OpenAI image edit failed: HTTP '+str(q.status_code)+' '+q.text[:800])
    result=cv2.imdecode(np.frombuffer(base64.b64decode(q.json()['data'][0]['b64_json']),np.uint8),cv2.IMREAD_COLOR)
    if result is None or result.shape[:2]!=(1024,1536):raise ValueError('Unexpected model output size; use a manual import to inspect it.')
    return {'result':png(cv2.resize(result[80:944],(W,H),interpolation=cv2.INTER_AREA))}

class Handler(BaseHTTPRequestHandler):
    def send(self,b,ctype,status=200):
        self.send_response(status); self.send_header('Content-Type',ctype); self.send_header('Content-Length',str(len(b))); self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b)
    def reply(self,d,status=200):self.send(json.dumps(d).encode(),'application/json',status)
    def do_GET(self):
        path=self.path.split('?')[0]
        if path=='/api/health':return self.reply({'local':True,'comfy':COMFY,'size':[W,H],'openai_key_available':bool(os.environ.get('OPENAI_API_KEY'))})
        names={'/':'index.html','/index.html':'index.html','/studio.js':'studio.js','/layered.js':'layered.js','/studio.css':'studio.css','/v4-assets.js':'v4-assets.js','/v10-assets.js':'v10-assets.js','/beats.js':'beats.js','/references.js':'references.js'}
        if path not in names:return self.reply({'error':'Not found'},404)
        p=ROOT/names[path];self.send(p.read_bytes(),(mimetypes.guess_type(p.name)[0] or 'text/plain')+'; charset=utf-8')
    def do_POST(self):
        # Browser cross-origin requests denied; no CORS headers. Only JSON requests accepted.
        origin=self.headers.get('Origin'); expected=f'http://127.0.0.1:{self.server.server_port}'
        if origin and origin!=expected:return self.reply({'error':'Cross-origin request denied'},403)
        if not self.headers.get('Content-Type','').startswith('application/json'):return self.reply({'error':'JSON required'},415)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=150_000_000:raise ValueError('Request exceeds size limit or is empty')
            d=json.loads(self.rfile.read(n)); routes={'/api/intervals':intervals,'/api/motion':motion,'/api/encode-frames':encode_frames,'/api/assemble':assemble,'/api/check-comfy':check_comfy,'/api/comfy':comfy,'/api/transfer':transfer,'/api/job-package':job_package,'/api/openai-image':openai_image}
            if self.path not in routes:return self.reply({'error':'Not found'},404)
            self.reply(routes[self.path](d))
        except Exception as e: self.reply({'error':str(e)},400)

def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--no-browser',action='store_true');a=p.parse_args(); url=f'http://127.0.0.1:{a.port}'
    s=ThreadingHTTPServer(('127.0.0.1',a.port),Handler);print('AF Production Studio: '+url,flush=True)
    if not a.no_browser:threading.Timer(.5,lambda:webbrowser.open(url)).start()
    try:s.serve_forever()
    except KeyboardInterrupt:pass
    finally:s.server_close()
if __name__=='__main__':main()
