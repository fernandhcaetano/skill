"""Extrai do PNG do logo o trajeto da agulha (circulo + tracos das letras) -> trajeto.json
uso: python3 trajeto.py logo.png trajeto.json [conferencia.png]"""
import sys,json,numpy as np,cv2
from skimage.graph import route_through_array
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter1d as gf
im=cv2.imread(sys.argv[1],-1); a=im[...,3]>127
cost=1/(edt(a)/10+1e-3)**5; cost[~a]=1e7
L,R='L','R'   # L = reta ; R = segue a curva da letra
T=[ # P R O G R A M A
[(176,520),L,(72,507),R,(105,430),R,(130,513)],
[(198,402),L,(110,351),R,(158,290),R,(160,376)],[(185,334),L,(240,329)],
[(216,225),R,(275,165),R,(328,215),R,(267,275),R,(216,225)],
[(454,101),R,(365,150),R,(425,202),R,(478,149),L,(433,156)],
[(526,191),L,(544,89),R,(620,125),R,(588,155),L,(535,147)],[(588,155),L,(606,207)],
[(659,206),L,(762,143),L,(745,262)],[(699,195),L,(747,223)],
[(754,298),L,(842,243),L,(813,327),L,(901,335),L,(813,393)],
[(826,428),L,(937,461),L,(841,527)],[(859,439),L,(866,502)],
# F I O S
[(257,817),L,(314,733),L,(375,771)],[(288,779),L,(340,811)],
[(407,796),L,(460,808)],[(430,802),L,(411,901)],[(383,897),L,(435,909)],
[(508,860),R,(567,805),R,(622,857),R,(560,912),R,(508,860)],
[(717,750),R,(660,785),R,(680,810),R,(740,794),R,(762,815),R,(692,858)]]
def resample(p):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=max(2,int(round(d[-1]))+1)
    s=np.linspace(0,d[-1],n); return np.c_[np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1])]
out=[]
th=np.linspace(np.pi,3*np.pi,3076); out.append(dict(pts=np.c_[501.5+491*np.cos(th),502+491*np.sin(th)].round(2).tolist(),corners=[]))
for t in T:
    pieces=[];i=0
    while i<len(t)-1:
        if t[i+1]==L: pieces.append(resample(np.array([t[i],t[i+2]],float)));i+=2
        else:
            q=[];j=i
            while j<len(t)-1 and t[j+1]==R:
                r,_=route_through_array(cost,t[j][::-1],t[j+2][::-1],fully_connected=True,geometric=True)
                q+=[(x,y) for y,x in r][(1 if q else 0):];j+=2
            q=resample(np.array(q,float)); closed=np.allclose(q[0],q[-1])
            if closed: q=np.c_[gf(q[:-1,0],9,mode='wrap'),gf(q[:-1,1],9,mode='wrap')]; q=np.r_[q,q[:1]]
            else:
                e=2*q[:1]-q[60:0:-1]; f=2*q[-1:]-q[-2:-62:-1]; z=np.r_[e,q,f]; q=np.c_[gf(z[:,0],7),gf(z[:,1],7)][60:-60]
            pieces.append(resample(q));i=j
    pts=pieces[0];c=[]
    for p in pieces[1:]:
        v,w=pts[-1]-pts[-8],p[7]-p[0]
        if v@w/np.hypot(*v)/np.hypot(*w)<.8: c.append(len(pts)-1)
        pts=np.r_[pts,p[1:]]
    out.append(dict(pts=pts.round(2).tolist(),corners=c))
json.dump(out,open(sys.argv[2],'w'))
print(len(out),[len(o['pts']) for o in out],[o['corners'] for o in out])
if len(sys.argv)>3:
    v=np.full(a.shape+(3,),255,np.uint8); m=np.zeros(a.shape,np.uint8)
    for o in out: cv2.polylines(m,[np.int32(np.array(o['pts'])*16)],False,255,20,cv2.LINE_AA,4)
    m=m>127; v[a&m]=(190,190,255); v[a&~m]=(0,0,255); v[m&~a]=(255,120,0); cv2.imwrite(sys.argv[3],v)
