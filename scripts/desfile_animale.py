# Edição do desfile Animale 35 anos: cortes no ritmo da música (123 BPM), sem legenda.
# Cor: só conversão HDR->SDR neutra (look próximo ao original do iPhone).
import subprocess, os
D = '/home/user/skill/raw/desfile/'
OUT = '/home/user/skill/out/desfile/'
os.makedirs(OUT, exist_ok=True)
TONE = ("zscale=w=1080:h=1920:t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
        "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=gamma=0.56:saturation=1.05:contrast=1.15,fps=30")
# (início na timeline, fim na timeline, arquivo, início no arquivo)
PLAN = [  # ela 0 = IMG_6582, ela 1 = ela1, ela 2 = IMG_6581 — abertura com cortes a cada 2 batidas
    (0.00, 1.42, 'IMG_6582', 0.50), (1.42, 2.30, 'IMG_6581', 0.80), (2.30, 3.30, 'IMG_6582', 2.60),
    (3.30, 4.27, 'ela1', 0.30), (4.27, 5.25, 'IMG_6581', 2.50), (5.25, 6.22, 'IMG_6582', 4.50),
    (6.22, 7.20, 'ela1', 1.60), (7.20, 8.17, 'IMG_6581', 5.00), (8.17, 9.15, 'ela1', 3.20),
    (9.15, 10.10, 'IMG_6582', 6.50),
    (10.10, 12.05, 'IMG_6574', 1.30), (12.05, 14.00, 'IMG_6575', 2.60), (14.00, 15.95, 'IMG_6578', 0.80),
    (15.95, 17.90, 'IMG_6577', 0.30),
    (17.90, 18.85, 'IMG_6572', 0.80), (18.85, 19.83, 'IMG_6572', 2.80), (19.83, 20.81, 'IMG_6576', 2.00),
    (20.81, 21.78, 'IMG_6575', 6.80), (21.78, 22.76, 'IMG_6574', 4.60), (22.76, 23.73, 'IMG_6575', 8.90),
    (23.73, 24.71, 'IMG_6578', 5.00), (24.71, 25.70, 'IMG_6579', 0.20), (25.70, 26.66, 'IMG_6575', 10.80),
    (26.66, 27.63, 'IMG_6573', 4.00), (27.63, 28.61, 'IMG_6581', 6.50), (28.61, 30.07, 'IMG_6582', 9.20),
]
FPS = 30
lst = []
for i, (a, b, f, s) in enumerate(PLAN):
    n = round(b * FPS) - round(a * FPS)
    o = f'{OUT}seg{i:02d}.mp4'
    if not os.environ.get('SO_MONTAR'): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(s), '-i', f'{D}{f}.mov', '-an', '-vf', TONE,
                    '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'medium', '-crf', '10', '-pix_fmt', 'yuv420p', o], check=True)
    lst.append(f"file '{o}'")
    print(i, f, s, n)
open(OUT + 'list.txt', 'w').write('\n'.join(lst) + '\n')
T = PLAN[-1][1]
# lettering pequeno no centro, 14,00–19,83 s, com fade
fc = ("[1:v]format=rgba,scale=520:-1,fade=t=in:st=0:d=0.4:alpha=1,fade=t=out:st=5.43:d=0.4:alpha=1,setpts=PTS+14.0/TB[l];"
      "[0:v][l]overlay=(W-w)/2:(H-h)/2:enable='between(t,14.0,19.83)'[v];"
      f"[2:a]atrim=0:{T},afade=t=out:st={T-1.2}:d=1.2,aresample=48000[a]")
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', OUT + 'list.txt',
                '-loop', '1', '-t', '5.83', '-i', D + 'lettering_despertar.png', '-i', D + 'musica.mp4',
                '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart',
                '-t', str(T), '/home/user/skill/out/Desfile_Animale35.mp4'], check=True)
print('ok')
