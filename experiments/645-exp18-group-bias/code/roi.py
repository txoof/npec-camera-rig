import struct,numpy as np
from PIL import Image,ImageDraw
def polys(fn):
    b=open(fn,'rb').read()
    top,left,bot,right=struct.unpack('>hhhh',b[8:16]); n=struct.unpack('>H',b[16:18])[0]
    opts=struct.unpack('>h',b[50:52])[0]
    ssz=struct.unpack('>i',b[36:40])[0]
    t=b[6]
    if t==1 and ssz>0:
        # composite: ssz = number of floats; segments
        fl=struct.unpack('>%df'%ssz,b[64:64+4*ssz])
        i=0; parts=[]; cur=[]
        while i<len(fl):
            s=int(fl[i]); i+=1
            if s==0:
                if len(cur)>2: parts.append(cur)
                cur=[(fl[i],fl[i+1])]; i+=2
            elif s==1: cur.append((fl[i],fl[i+1])); i+=2
            elif s==2: cur.append((fl[i+2],fl[i+3])); i+=4
            elif s==3: cur.append((fl[i+4],fl[i+5])); i+=6
            elif s==4:
                if len(cur)>2: parts.append(cur)
                cur=[]
            else: raise ValueError(s)
        if len(cur)>2: parts.append(cur)
        return parts,'composite'
    if t==1: return [[(left,top),(right,top),(right,bot),(left,bot)]],'rect'
    if t not in (0,7,8): raise ValueError('ROI type %d not handled (polygon, freehand, traced only)'%t)
    if opts&128:  # SUB_PIXEL_RESOLUTION: float coordinates follow the integer ones, absolute
        o=64+4*n; fx=struct.unpack('>%df'%n,b[o:o+4*n]); fy=struct.unpack('>%df'%n,b[o+4*n:o+8*n])
        return [list(zip(fx,fy))],'subpixel%d'%t
    xs=struct.unpack('>%dh'%n,b[64:64+2*n]); ys=struct.unpack('>%dh'%n,b[64+2*n:64+4*n])
    return [[(left+x,top+y) for x,y in zip(xs,ys)]],'poly%d'%t
def area(fn):
    parts,kind=polys(fn)
    from matplotlib.path import Path
    xs=[p[0] for q in parts for p in q]; ys=[p[1] for q in parts for p in q]
    x0,x1,y0,y1=int(min(xs))-1,int(max(xs))+2,int(min(ys))-1,int(max(ys))+2
    gx,gy=np.meshgrid(np.arange(x0,x1)+0.5,np.arange(y0,y1)+0.5)
    pts=np.c_[gx.ravel(),gy.ravel()]
    acc=np.zeros(len(pts),bool)
    for q in parts: acc^=Path(q).contains_points(pts)
    return int(acc.sum()),kind,len(parts)
