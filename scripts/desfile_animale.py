# Edição do desfile Animale 35 anos: cortes no ritmo da música (123 BPM), sem legenda.
# Cor: só conversão HDR->SDR neutra (look próximo ao original do iPhone).
import subprocess, os
D = '/home/user/skill/raw/desfile/'
OUT = '/home/user/skill/out/desfile/'
os.makedirs(OUT, exist_ok=True)
TONE = ("zscale=w=1080:h=1920:t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
        "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=gamma=0.56:saturation=1.05:contrast=1.15,fps=30")
# (início na timeline, fim na timeline, arquivo, início no arquivo)
PLAN = [  # estilista em sequência linear (≤5 s), depois foco no desfile; só cortes secos
    (0.00, 1.42, 'IMG_6582', 0.50),   # ela 0: entrando
    (1.42, 2.81, 'ela1', 0.30),       # ela 1: de frente, batendo palma
    (2.81, 3.78, 'ela1', 3.20),       # ela 1: abraço
    (3.78, 4.76, 'IMG_6581', 5.00),   # ela 2: indo embora
    (4.76, 6.71, 'IMG_6577', 0.30), (6.71, 8.66, 'IMG_6574', 1.30), (8.66, 10.10, 'IMG_6576', 1.80),
    (10.10, 12.05, 'IMG_6575', 2.60), (12.05, 14.00, 'IMG_6578', 0.80), (14.00, 15.95, 'IMG_6572', 0.80),
    (15.95, 17.90, 'IMG_6575', 6.80), (17.90, 19.83, 'IMG_6574', 4.40), (19.83, 21.78, 'IMG_6575', 8.90),
    (21.78, 23.73, 'IMG_6577', 5.50), (23.73, 25.70, 'IMG_6575', 10.40), (25.70, 27.63, 'IMG_6572', 2.80),
    (27.63, 30.07, 'IMG_6573', 3.50),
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
# lettering pequeno no centro, 14,00–19,83 s, sem efeito (entra e sai seco)
fc = ("[1:v]format=rgba,scale=520:-1,setpts=PTS+14.0/TB[l];"
      "[0:v][l]overlay=(W-w)/2:(H-h)/2:enable='between(t,14.0,19.83)'[v];"
      f"[2:a]atrim=0:{T},afade=t=out:st={T-1.2}:d=1.2,aresample=48000[a]")
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', OUT + 'list.txt',
                '-loop', '1', '-t', '5.83', '-i', D + 'lettering_despertar.png', '-i', D + 'musica.mp4',
                '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart',
                '-t', str(T), '/home/user/skill/out/Desfile_Animale35.mp4'], check=True)
print('ok')
