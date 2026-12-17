# uso: look.py fonte.MOV saida.mp4 "ini-fim[*vel],..."   (vel <1 = câmera lenta; fonte 60 fps)
import sys, subprocess, os, tempfile
src, out, spec = sys.argv[1:4]
TM=("zscale=t=linear:npl=240,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
    "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=1080:1920:flags=lanczos,setsar=1")
d=tempfile.mkdtemp(dir="/tmp/claude-0/s/984532936195/scratchpad")
lst=[]
for k,s in enumerate(spec.split(",")):
    v=1.0
    if "*" in s: s,v=s.split("*"); v=float(v)
    a,b=map(float,s.split("-"))
    o=f"{d}/s{k:02d}.mp4"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{a:.3f}","-t",f"{b-a:.3f}","-i",src,"-an","-vf",
        f"{TM},setpts=PTS/{v},fps=30","-c:v","libx264","-crf","15","-preset","fast",o],check=True)
    lst.append(f"file '{os.path.abspath(o)}'")
open(f"{d}/l.txt","w").write("\n".join(lst))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{d}/l.txt","-f","lavfi","-i","anullsrc=r=48000:cl=stereo",
  "-map","0:v","-map","1:a","-shortest","-c:v","libx264","-crf","18","-preset","medium","-profile:v","high","-pix_fmt","yuv420p",
  "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-c:a","aac","-movflags","+faststart",out],check=True)
print(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out],capture_output=True,text=True).stdout)
