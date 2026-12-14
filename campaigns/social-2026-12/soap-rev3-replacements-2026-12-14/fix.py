import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
SRC='src/'
def crop_prod(name):
    im=Image.open(SRC+name+'.jpg').convert('RGB'); a=np.asarray(im).astype(int)
    bgc=np.median(a[:10].reshape(-1,3),axis=0); m=(np.abs(a-bgc).max(axis=2)>12); ys,xs=np.where(m)
    return im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)), im.getpixel((5,5))
def process(path,order,out,boxes=None):
    im=Image.open(path).convert('RGB'); im0=im.copy(); a=np.asarray(im).astype(int)
    bg=a[8,8]
    card=(np.abs(a-bg).sum(axis=2)>25)
    lab,n=nd.label(card); sizes=nd.sum(card,lab,range(1,n+1))
    H,W=a.shape[:2]
    cards=[]
    for i,s in enumerate(sizes):
        if s>W*H*0.02:
            sl=nd.find_objects((lab==i+1).astype(int))[0]
            y0,y1,x0,x1=sl[0].start,sl[0].stop,sl[1].start,sl[1].stop
            if (y1-y0)>80 and (x1-x0)>80: cards.append((y0,y1,x0,x1))
    cards.sort(key=lambda c:(round(c[0]/60),c[2]))
    if boxes: cards=boxes
    import statistics as st
    wm=st.median([c[3]-c[2] for c in cards]); hm=st.median([c[1]-c[0] for c in cards])
    fixed=[]
    for c in cards:
        y0,y1,x0,x1=c
        if abs((x1-x0)-wm)>8 or abs((y1-y0)-hm)>8:
            y0=y1-hm if (y1-y0)<hm else y0; y1=y0+hm; x1=x0+wm
        fixed.append((int(y0),int(y1),int(x0),int(x1)))
    cards=fixed if not boxes else boxes
    if len(cards)<len(order):
        rows=sorted(set(c[0] for c in cards)); cols=sorted(set(c[2] for c in cards))
        have={(c[0],c[2]) for c in cards}
        for r in rows:
            for cc in cols:
                if (r,cc) not in have: cards.append((r,r+int(hm),cc,cc+int(wm)))
        cards.sort(key=lambda c:(round(c[0]/60),c[2]))
    print(path,len(cards),cards)
    assert len(cards)==len(order),(len(cards),order)
    for (y0,y1,x0,x1),name in zip(cards,order):
        sub=a[y0:y1,x0:x1]
        nw=(sub.min(axis=2)<238)
        nw=nd.binary_dilation(nw,iterations=6)
        l2,n2=nd.label(nw); s2=nd.sum(nw,l2,range(1,n2+1))
        k=int(np.argmax(s2))+1
        sl=nd.find_objects((l2==k).astype(int))[0]
        py0,py1,px0,px1=sl[0].start,sl[0].stop,sl[1].start,sl[1].stop
        bw,bh=px1-px0,py1-py0
        photo = bw>(x1-x0)*0.9   # full-bleed photo tile
        sib=[c for c in cards if c!=(y0,y1,x0,x1)][0]
        cc=tuple(int(v) for v in a[sib[0]+10, (sib[2]+sib[3])//2])
        if photo:
            im.paste(cc,(x0+px0,y0+py0,x0+px1,y0+py1))
            sy0,sy1,sx0,sx1=sib; K=34
            for (dy,dx) in [(0,0),(0,1),(1,0),(1,1)]:
                syy=sy0 if dy==0 else sy1-K; sxx=sx0 if dx==0 else sx1-K
                tyy=y0 if dy==0 else y1-K; txx=x0 if dx==0 else x1-K
                im.paste(im0.crop((sxx,syy,sxx+K,syy+K)),(txx,tyy))
            tw,th=int(bw*0.80),int(bh*0.80)
        else:
            im.paste(tuple(int(v) for v in a[y0+10,(x0+x1)//2]),(x0+px0+2,y0+py0+2,x0+px1-2,y0+py1-2))
            tw,th=int(bw*1.0),int(bh*1.0)
        p,_=crop_prod(name)
        sc=min(tw/p.width,th/p.height); p=p.resize((max(1,int(p.width*sc)),max(1,int(p.height*sc))),Image.LANCZOS)
        cx=x0+(px0+px1)//2; cy=y0+(py0+py1)//2
        pa=np.asarray(p).astype(int); pbg=np.median(np.concatenate([pa[0],pa[-1],pa[:,0],pa[:,-1]]),axis=0)
        d=np.abs(pa-pbg).max(axis=2); al=np.clip((d-3)/14.0,0,1)
        m=Image.fromarray((al*255).astype('uint8'))
        im.paste(p,(cx-p.width//2,cy-p.height//2),m)
    im.save(out,quality=94)
G=['charcoal','aloe','slumber','sandalwood','coconut','milkhoney']
S='/home/claude/sched/'
R=lambda ys,xs:[(y0,y1,x0,x1) for (y0,y1) in ys for (x0,x1) in xs]
g1=R([(434,726),(828,1120)],[(84,376),(395,686),(704,996)])
g2=[(396,837,85,525),(396,837,555,996)]
gx=R([(179,350),(360,531)],[(607,778),(788,959),(969,1140)])
import sys
if len(sys.argv)>1:
    process(S+'d1231.jpg',['charcoal','sandalwood'],'d1231.jpg'); sys.exit()
process(S+'dec21_s1.jpg',G,'dec21_s1.jpg',g1)
process(S+'dec21_s2.jpg',G[0:2],'dec21_s2.jpg',g2)
process(S+'dec21_s3.jpg',G[2:4],'dec21_s3.jpg',g2)
process(S+'dec21_s4.jpg',G[4:6],'dec21_s4.jpg',g2)
process(S+'dec21_x.jpg',G,'dec21_x.jpg',gx)
