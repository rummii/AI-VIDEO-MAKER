import os, subprocess, json
from PIL import Image, ImageDraw
ff = r'tools\ffmpeg\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe'
fp = r'tools\ffmpeg\ffmpeg-9.0.2-essentials_build\bin\ffprobe.exe'
outdir = r'C:\Users\ahmad\AppData\Local\Temp\opencode\scout'
os.makedirs(outdir, exist_ok=True)
clips = [f for f in os.listdir('footage') if f.lower().endswith(('.mov','.mp4'))]
thumbs = []
for c in sorted(clips):
    dur = float(subprocess.check_output([fp,'-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1','footage/'+c]).strip())
    for frac in (0.15, 0.5, 0.85):
        t = dur*frac
        out = os.path.join(outdir, c.replace('.','_')+f'_{frac}.jpg')
        subprocess.run([ff,'-y','-loglevel','error','-ss',str(t),'-i','footage/'+c,'-frames:v','1','-q:v','5','-vf','scale=200:356',out], capture_output=True)
        im = Image.open(out).convert('RGB')
        thumbs.append((c, f'{t:.0f}s', im))
cols = 9
cellw, cellh = 200, 380
sheet = Image.new('RGB', (cols*cellw, ((len(thumbs)+cols-1)//cols)*cellh), (20,20,20))
d = ImageDraw.Draw(sheet)
for i,(c,t,im) in enumerate(thumbs):
    x, y = (i%cols)*cellw, (i//cols)*cellh
    sheet.paste(im, (x,y+20))
    d.text((x+2,y+2), f'{c[:12]} {t}', fill=(255,255,0))
sheet.save(os.path.join(outdir,'sheet.jpg'), quality=88)
print('clips:', len(clips), 'thumbs:', len(thumbs))
for c in sorted(clips):
    print(c)
