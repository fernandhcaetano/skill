# Parte 1 do desfile: estilistas (≤5 s) com lettering, música começa em 5,25 s para a batida cair na entrada do desfile.
import subprocess, os
D = '/home/user/skill/raw/desfile/'; OUT = '/home/user/skill/out/desfile/'; os.makedirs(OUT, exist_ok=True)
TONE = ("zscale=w=1080:h=1920:t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
        "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=gamma=0.56:saturation=1.05:contrast=1.15,fps=30")
M0 = 5.25   # início da música; a batida forte (10,10 s) cai em 4,85 s
PLAN = [
    (0.00, 1.95, 'IMG_6582', 0.50),  # ela 0: entrando
    (1.95, 2.92, 'ela1', 0.30),      # ela 1: de frente, batendo palma
    (2.92, 3.90, 'ela1', 3.20),      # ela 1: abraço
    (3.90, 4.85, 'IMG_6581', 5.00),  # ela 2: indo embora
    (4.85, 6.80, 'IMG_6577', 0.30),  # 1º look do desfile, já na batida
]
FPS = 30; lst = []
for i, (a, b, f, s) in enumerate(PLAN):
    n = round(b * FPS) - round(a * FPS); o = f'{OUT}p1_{i:02d}.mp4'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(s), '-i', f'{D}{f}.mov', '-an', '-vf', TONE,
                    '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'medium', '-crf', '10', '-pix_fmt', 'yuv420p', o], check=True)
    lst.append(f"file '{o}'")
open(OUT + 'p1_list.txt', 'w').write('\n'.join(lst) + '\n')
T = PLAN[-1][1]
fc = ("[1:v]format=rgba,scale=520:-1[l];[0:v][l]overlay=(W-w)/2:(H-h)/2:enable='lt(t,4.85)'[v];"
      f"[2:a]atrim={M0}:{M0 + T},asetpts=PTS-STARTPTS,aresample=48000[a]")
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', OUT + 'p1_list.txt',
                '-loop', '1', '-t', str(T), '-i', D + 'lettering_despertar.png', '-i', D + 'musica.mp4',
                '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
                '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart',
                '-t', str(T), '/home/user/skill/out/Desfile_Parte1_Estilistas.mp4'], check=True)
print('ok')
