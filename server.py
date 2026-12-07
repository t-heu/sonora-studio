import os, re, json, shutil, subprocess, tempfile, uuid, sys, threading, textwrap
from PIL import Image, ImageOps, ImageDraw, ImageFont
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlsplit, parse_qs
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'media'; DATA.mkdir(exist_ok=True)
MAX=200*1024*1024

def run(args, timeout=180, cwd=None):
    p=subprocess.run(args, capture_output=True, text=True, timeout=timeout, cwd=cwd)
    if p.returncode: raise ValueError((p.stderr or p.stdout or 'Falha ao processar mídia.')[-900:])
    return p.stdout

def probe(p):
    return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)],30))
def duration(p): return float(probe(p)['format']['duration'])
def has_audio(p): return any(s['codec_type']=='audio' for s in probe(p)['streams'])
def path_for(name):
    if not re.fullmatch(r'[a-f0-9]{32}\.(mp4|m4a|png|webp)',name or ''): raise ValueError('Arquivo inválido.')
    p=DATA/name
    if not p.is_file(): raise ValueError('Arquivo não encontrado.')
    return p

def ingest(src, kind='video'):
    out=DATA/(uuid.uuid4().hex+('.mp4' if kind=='video' else '.m4a'))
    opts=['-map','0:v:0','-map','0:a:0?','-vf','scale=1280:1280:force_original_aspect_ratio=decrease:force_divisible_by=2','-c:v','libx264','-preset','fast','-crf','23','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart'] if kind=='video' else ['-vn','-c:a','aac','-b:a','128k']
    try: run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(src),*opts,str(out)])
    except Exception: out.unlink(missing_ok=True); raise
    return {'file':out.name,'duration':duration(out),'audio':has_audio(out)}

def youtube(url):
    u=urlsplit(url); host=u.hostname or ''
    if u.scheme!='https' or host not in ('youtube.com','www.youtube.com','m.youtube.com','youtu.be','www.youtu.be') or u.username or u.password: raise ValueError('Informe um link HTTPS válido do YouTube.')
    vid=(u.path.split('/')[1] if host.endswith('youtu.be') and len(u.path.split('/'))>1 else (u.path.split('/')[2] if u.path.startswith(('/shorts/','/live/','/embed/')) else parse_qs(u.query).get('v',[''])[0]))
    if not re.fullmatch(r'[\w-]{11}',vid): raise ValueError('Link de vídeo inválido.')
    with tempfile.TemporaryDirectory() as d:
        target=Path(d)/'source.%(ext)s'
        cmd=[sys.executable,'-m','yt_dlp','--no-playlist','--max-filesize','180M','--match-filter','duration <= 1800 & !is_live','-f','bv*[height<=720]+ba/b[height<=720]/b','--merge-output-format','mp4','-o',str(target),'https://www.youtube.com/watch?v='+vid]
        run(cmd,240)
        files=[p for p in Path(d).iterdir() if p.is_file() and p.suffix not in ('.part','.ytdl')]
        if len(files)!=1: raise ValueError('Não foi possível obter o vídeo. Envie o arquivo de vídeo.')
        return ingest(files[0])

def font_path():
    for p in [Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/'arialbd.ttf', Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'), Path('/System/Library/Fonts/Supplemental/Arial Bold.ttf')]:
        if p.is_file(): return p
    return None

def ingest_image(src):
    out=DATA/(uuid.uuid4().hex+'.png')
    with Image.open(src) as raw:
        if raw.width*raw.height>40_000_000: raise ValueError('Imagem muito grande.')
        im=ImageOps.exif_transpose(raw).convert('RGBA'); im.thumbnail((2048,2048)); im.save(out)
    return {'file':out.name,'duration':0,'audio':False,'kind':'image'}

def render_static(o):
    src=path_for(o['file']); out=DATA/(uuid.uuid4().hex+'.webp')
    with tempfile.TemporaryDirectory() as d:
        frame=Path(d)/'frame.png'
        if src.suffix=='.png': frame=src
        elif src.suffix=='.mp4':
            t=max(0,min(float(o.get('start',0)),max(0,duration(src)-.1)))
            run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(src),'-frames:v','1',str(frame)],45)
        else: raise ValueError('Escolha uma imagem ou vídeo.')
        with Image.open(frame) as raw: im=raw.convert('RGBA')
        if o.get('fit')=='cover': im=ImageOps.fit(im,(512,512),Image.Resampling.LANCZOS)
        else:
            im.thumbnail((512,512),Image.Resampling.LANCZOS); bg=Image.new('RGBA',(512,512)); bg.alpha_composite(im,((512-im.width)//2,(512-im.height)//2)); im=bg
        txt=str(o.get('text',''))[:160].strip()
        if txt:
            size=max(18,min(76,int(o.get('size',40)))); font=ImageFont.truetype(str(font_path()),size) if font_path() else ImageFont.load_default(size=size)
            draw=ImageDraw.Draw(im); lines=[]
            for raw in txt.splitlines():
                line=''
                for ch in raw:
                    if line and draw.textlength(line+ch,font=font)>460: lines.append(line.rstrip()); line=ch.lstrip()
                    else: line+=ch
                lines.append(line)
            txt='\n'.join(lines); box=draw.multiline_textbbox((0,0),txt,font=font,align='center',stroke_width=3,spacing=5); w=box[2]-box[0]; h=box[3]-box[1]
            pos=o.get('position'); y=24 if pos=='top' else (512-h)/2 if pos=='middle' else 512-h-28
            color=o.get('color','#ffffff'); color=color if re.fullmatch(r'#[0-9a-fA-F]{6}',color) else '#ffffff'
            draw.multiline_text(((512-w)/2-box[0],max(0,y)-box[1]),txt,font=font,fill=color,stroke_width=3,stroke_fill='black',align='center',spacing=5)
        for quality in (90,75,60,45,30,15,5,0):
            im.save(out,'WEBP',quality=quality,method=6)
            if out.stat().st_size<=100000: break
        else: out.unlink(missing_ok=True); raise ValueError('Não foi possível reduzir a imagem a 100 KB.')
        fallback=DATA/(uuid.uuid4().hex+'.png'); im.save(fallback)
    return {'file':out.name,'fallback':fallback.name,'duration':0,'audio':False,'kind':'static','bytes':out.stat().st_size}

def render_animated(o):
    base=render({**o,'audioMode':'mute'}); src=path_for(base['file']); out=DATA/(uuid.uuid4().hex+'.webp')
    try:
        for fps,q in [(15,75),(12,60),(10,45),(8,35),(6,25),(4,15),(3,5),(2,0)]:
            run(['ffmpeg','-v','error','-y','-i',str(src),'-an','-vf',f'fps={fps}','-c:v','libwebp_anim','-lossless','0','-quality',str(q),'-loop','0',str(out)],90)
            with Image.open(out) as im:
                frames=getattr(im,'n_frames',1); ms=0
                for i in range(frames): im.seek(i); im.load(); ms+=im.info.get('duration',0)
            if 1<frames and ms<=10000 and out.stat().st_size<=500000: return {'file':out.name,'fallback':src.name,'duration':ms/1000,'audio':False,'kind':'animated','bytes':out.stat().st_size}
        raise ValueError('Não foi possível criar WebP animado dentro de 500 KB e 10 s. Selecione um trecho menor ou com mais movimento.')
    except Exception: out.unlink(missing_ok=True); src.unlink(missing_ok=True); raise

def export_media(o):
    kind=o.get('mode','sound')
    if kind=='static': return render_static(o)
    if kind=='animated': return render_animated(o)
    if kind!='sound': raise ValueError('Tipo inválido.')
    if float(o['end'])-float(o['start'])>5.00001: raise ValueError('Modo sonoro: selecione até 5 segundos.')
    if o.get('audioMode')=='mute' or (o.get('audioMode','original')=='original' and not has_audio(path_for(o['file']))): raise ValueError('Selecione um vídeo com áudio ou adicione um áudio de substituição.')
    result=render(o); result['kind']='sound'; result['bytes']=path_for(result['file']).stat().st_size; return result

def render(o):
    src=path_for(o['file']); dur=duration(src); start=float(o['start']); end=float(o['end']); span=end-start
    if not (0<=start<end<=dur+0.08 and .25<=span<=10.00001): raise ValueError('Selecione entre 0,25 e 10 segundos dentro do vídeo.')
    out=DATA/(uuid.uuid4().hex+'.mp4')
    mode=o.get('audioMode','original'); vol=min(2,max(0,float(o.get('volume',100))/100))
    if mode not in ('original','mute','replace'): raise ValueError('Modo de áudio inválido.')
    args=['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(start),'-i',str(src)]
    if mode=='replace': args+=['-ss',str(max(0,float(o.get('audioStart',0)))),'-i',str(path_for(o.get('audioFile',''))) ]
    vf='scale=512:512:force_original_aspect_ratio=increase,crop=512:512,setsar=1' if o.get('fit')=='cover' else 'scale=512:512:force_original_aspect_ratio=decrease,pad=512:512:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1'
    with tempfile.TemporaryDirectory() as d:
        txt=str(o.get('text',''))[:160].strip()
        if txt:
            p=Path(d)/'caption.txt'; p.write_text(txt,encoding='utf8')
            size=max(18,min(76,int(o.get('size',40))))
            color=o.get('color','#ffffff'); color=color if re.fullmatch(r'#[0-9a-fA-F]{6}',color) else '#ffffff'
            pos={'top':'24','middle':'(h-th)/2','bottom':'h-th-28'}.get(o.get('position'),'h-th-28')
            # Wrap by approximate glyph width so captions fit the square.
            import textwrap
            p.write_text('\n'.join(line for raw in txt.splitlines() for line in (textwrap.wrap(raw,width=max(8,int(470/(size*.56)))) or [''])),encoding='utf8')
            font=font_path(); fontopt="font='Arial':"
            if font:
                shutil.copyfile(font,Path(d)/'caption.ttf'); fontopt="fontfile=caption.ttf:"
            vf+=f",drawtext={fontopt}textfile=caption.txt:expansion=none:fontsize={size}:fontcolor=0x{color[1:]}:borderw=3:bordercolor=black:x=(w-tw)/2:y={pos}:line_spacing=5"
        args+=['-map','0:v:0','-vf',vf+',fps=25']
        if mode=='mute' or (mode=='original' and not has_audio(src)): args+=['-an']
        else: args+=['-map','1:a:0' if mode=='replace' else '0:a:0','-af',f'volume={vol},apad','-c:a','aac','-b:a','128k']
        args+=['-t',str(span),'-c:v','libx264','-preset','fast','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
        try: run(args,90,cwd=d)
        except Exception: out.unlink(missing_ok=True); raise
    return {'file':out.name,'duration':duration(out),'audio':has_audio(out)}

class Handler(BaseHTTPRequestHandler):
    def send_json(self,obj,status=200):
        b=json.dumps(obj,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def serve(self,p,ctype,download=False):
        size=p.stat().st_size; start=0; end=size-1; status=200
        r=self.headers.get('Range')
        if r:
            m=re.fullmatch(r'bytes=(\d*)-(\d*)',r)
            if not m: self.send_error(416); return
            a,b=m.groups(); start=int(a) if a else max(0,size-int(b or 0)); end=min(size-1,int(b)) if a and b else size-1
            if start>end: self.send_error(416); return
            status=206
        self.send_response(status); self.send_header('Content-Type',ctype); self.send_header('Accept-Ranges','bytes'); self.send_header('Content-Length',str(end-start+1)); self.send_header('Cache-Control','no-store')
        if status==206:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
        if download:self.send_header('Content-Disposition',f'attachment; filename="figurinha{p.suffix}"')
        self.end_headers()
        with p.open('rb') as f:
            f.seek(start); left=end-start+1
            while left:
                b=f.read(min(left,65536)); self.wfile.write(b); left-=len(b)
    def do_GET(self):
        try:
            u=urlsplit(self.path)
            if u.path=='/': self.serve(ROOT/'index.html','text/html; charset=utf-8')
            elif u.path.startswith('/media/'): 
                p=path_for(u.path.split('/')[-1]); self.serve(p,{'.mp4':'video/mp4','.m4a':'audio/mp4','.png':'image/png','.webp':'image/webp'}[p.suffix],'download' in parse_qs(u.query))
            else:self.send_error(404)
        except (BrokenPipeError,ConnectionResetError):pass
        except Exception:self.send_error(404)
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length',0)); route=urlsplit(self.path).path
            if not 0<n<=MAX: raise ValueError('Arquivo vazio ou maior que 200 MB.')
            if self.headers.get('Origin') and self.headers['Origin'] not in ('http://'+self.headers.get('Host',''), 'https://'+self.headers.get('Host','')):raise ValueError('Origem não autorizada.')
            if route in ('/api/video','/api/audio','/api/image'):
                with tempfile.TemporaryDirectory() as d:
                    p=Path(d)/'upload'; remaining=n
                    with p.open('wb') as f:
                        while remaining:
                            b=self.rfile.read(min(remaining,65536))
                            if not b: raise ValueError('Upload incompleto.')
                            f.write(b); remaining-=len(b)
                    result=ingest_image(p) if route.endswith('image') else ingest(p,'video' if route.endswith('video') else 'audio')
            elif route in ('/api/youtube','/api/export'):
                if n>16000:raise ValueError('Solicitação muito grande.')
                o=json.loads(self.rfile.read(n)); result=youtube(o['url']) if route.endswith('youtube') else export_media(o)
            else: self.send_error(404);return
            self.send_json(result)
        except Exception as e: self.send_json({'error':str(e)},400)

if __name__=='__main__':
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'): sys.exit('Instale FFmpeg e FFprobe antes de executar.')
    print('Sonora Studio: http://127.0.0.1:8765',flush=True); ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
