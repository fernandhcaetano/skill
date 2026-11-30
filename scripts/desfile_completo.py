# Desfile Animale D35PERTAR — vídeo completo.
# Só HDR->SDR padrão (sem ajuste de cor), só cortes secos na batida (123 BPM ~ 0,4875 s/batida).
# Parte 1 (0–4,85 s): estilistas + lettering. Batida entra em 4,85 s com o desfile.
# Final: desfile de costas (IMG_6570) desfoca e o lettering volta.
import subprocess, os
D = '/home/user/skill/raw/desfile/'; OUT = '/home/user/skill/out/desfile/'; os.makedirs(OUT, exist_ok=True)
TONE = ("zscale=w=1080:h=1920:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable,"
        "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30")
M0 = 5.25
B = 0.4875  # 1 batida
t0 = 4.85
def at(k): return round(t0 + k * B, 3)
PLAN = [
    (0.00, 1.95, 'IMG_6582', 0.50),  # ela 0: entrando
    (1.95, 2.92, 'ela1', 0.30),      # ela 1: batendo palma
    (2.92, 3.90, 'ela1', 3.20),      # ela 1: abraço
    (3.90, t0,   'IMG_6581', 5.00),  # ela 2: indo embora
]
RUN = [  # (batidas, arquivo, início, velocidade, zoom)  F=frente S=lado W=aberto — nunca 2 S seguidos
    (4, 'IMG_6577', 0.30, 1, 1),     # F laranja
    (4, 'IMG_6574', 1.30, 0.55, 1),  # F roxo — câmera lenta
    (8, 'IMG_6562', 2.60, 0.6, 1.3), # F modelo rosa na passarela — câmera lenta + aproximado
    (4, 'IMG_6575', 2.60, 1, 1),     # F
    (2, 'IMG_6578', 0.80, 1, 1.35),  # F jaqueta amarela — aproximado
    (2, 'IMG_6568', 1.20, 1, 1),     # S
    (4, 'IMG_6572', 0.80, 1, 1),     # F grupo
    (2, 'IMG_6576', 2.00, 1, 1),     # F vermelho
    (2, 'IMG_6566', 3.00, 1, 1),     # S
    (4, 'IMG_6575', 8.90, 0.55, 1),  # F branco esvoaçante — câmera lenta
    (2, 'IMG_6574', 4.40, 1, 1),     # F camisa branca
    (2, 'IMG_6565', 6.00, 1, 1),     # S/W
    (2, 'IMG_6575', 6.80, 1, 1.35),  # F verde — aproximado
    (4, 'IMG_6577', 5.00, 1, 1),     # F laranja longo
    (2, 'IMG_6566', 0.30, 1, 1),     # S rosa de lado (antes em 0:10, agora mais pro final)
    (2, 'IMG_6575', 10.80, 1, 1),    # F oliva
    (4, 'IMG_6569', 1.00, 1, 1),     # W fila
]
k = 0
FX = {}
for n, f, s, sp, z in RUN:
    FX[len(PLAN)] = (sp, z); PLAN.append((at(k), at(k + n), f, s)); k += n
FIM_INI = at(k); FIM_DUR = 5.0
PLAN.append((FIM_INI, round(FIM_INI + FIM_DUR, 3), 'IMG_6570', 2.0))  # costas: desfoca e entra o lettering
FPS = 30; lst = []
for i, (a, b, f, s) in enumerate(PLAN):
    n = round(b * FPS) - round(a * FPS); o = f'{OUT}c_{i:02d}.mp4'
    vf = TONE
    sp, z = FX.get(i, (1, 1))
    if z != 1: vf = f"crop=iw/{z}:ih/{z}:(iw-ow)/2:(ih-oh)*0.55," + vf
    if sp != 1: vf += f",setpts=PTS/{sp},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
    if f == 'IMG_6570':  # desfoque entra em 0,6 s a partir de 1,2 s do plano
        vf = TONE + ",split[a][b];[b]boxblur=28:2,format=yuva420p,fade=t=in:st=1.2:d=0.6:alpha=1[bb];[a][bb]overlay,format=yuv420p"
    if not os.environ.get('SO_MONTAR') or i==int(os.environ.get('SO_SEG','-1')):
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(s), '-i', f'{D}{f}.mov', '-an',
                        '-filter_complex', vf, '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'medium', '-crf', '10',
                        '-pix_fmt', 'yuv420p', o], check=True)
    lst.append(f"file '{o}'"); print(i, f, s, a, b)
open(OUT + 'c_list.txt', 'w').write('\n'.join(lst) + '\n')
T = PLAN[-1][1]; L2 = FIM_INI + 1.5
fc = (f"[1:v]format=rgba,scale=520:-1,split[l1][l2];"
      f"[0:v][l1]overlay=(W-w)/2:(H-h)/2:enable='lt(t,{t0})'[v1];"
      f"[v1][l2]overlay=(W-w)/2:(H-h)/2:enable='gte(t,{L2})'[v];"
      f"[2:a]atrim={M0},asetpts=PTS-STARTPTS,aresample=48000,apad[a]")
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', OUT + 'c_list.txt',
                '-loop', '1', '-t', str(T), '-i', D + 'lettering_despertar.png', '-i', D + 'musica.mp4',
                '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart',
                '-t', str(T), '/home/user/skill/out/Desfile_Animale_D35PERTAR.mp4'], check=True)
print('ok', T, 'lettering final em', L2)
