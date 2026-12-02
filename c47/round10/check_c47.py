"""Independent exact checker for C47 (Tao 47a) lower-bound certificates, format c47-witness-rectangles-v1.
Written separately from the search/producer code in this job. Standard library only.
Claim checked: for the periodic measure mu (atoms in [0,Px)x[0,Py), extended by the period lattice),
every witness (box B, radius r, rectangle R) satisfies mu(B) > lam*4r^2 (strict) and R ⊆ [b-r,a+r]x[e-r,c+r]
inside the closed cell, so M mu > lam on R; the bound is q = lam*|union R| / mu(cell).
All arithmetic is on integers after scaling by common denominators.
Usage: check_c47.py CERT.json [--claim RATIONAL]   (exit 0 iff valid and ratio > claim if given)"""
import json,sys,math,bisect,hashlib
from fractions import Fraction as F
class Bad(Exception): pass
def req(c,msg='invalid'):
    if not c: raise Bad(msg)
def main():
    path=sys.argv[1];claim=F(sys.argv[sys.argv.index('--claim')+1]) if '--claim' in sys.argv else None
    raw=open(path,'rb').read();c=json.loads(raw)
    req(c['format']=='c47-witness-rectangles-v1')
    m=c['measure'];Px,Py,lam=F(m['Px']),F(m['Py']),F(m['lam']);req(Px>0 and Py>0 and lam>0)
    pts=[tuple(F(v) for v in p) for p in m['pts']];req(pts and all(len(p)==3 for p in pts))
    W=[(tuple(F(v) for v in w['box']),F(w['radius']),tuple(F(v) for v in w['rectangle'])) for w in c['witnesses']];req(W)
    # common denominators for x-type and y-type quantities (boxes, rectangles, radius enter both)
    dx=math.lcm(Px.denominator,*(p[0].denominator for p in pts),*(b[0].denominator for b,_,_ in W),*(b[1].denominator for b,_,_ in W))
    dy=math.lcm(Py.denominator,*(p[1].denominator for p in pts),*(b[2].denominator for b,_,_ in W),*(b[3].denominator for b,_,_ in W))
    PX,PY=Px*dx,Py*dy;req(PX.denominator==1 and PY.denominator==1);PX,PY=int(PX),int(PY)
    xs=[int(p[0]*dx) for p in pts];ys=[int(p[1]*dy) for p in pts];ms=[p[2] for p in pts]
    for x,y,mm in zip(xs,ys,ms): req(0<=x<PX and 0<=y<PY and mm>0,'atom outside half-open cell or nonpositive mass')
    req(len(set(zip(xs,ys)))==len(xs),'duplicate atom position')
    order=sorted(range(len(xs)),key=lambda i:xs[i]);sx=[xs[i] for i in order]
    total=sum(ms)
    rects=[];minslack=None
    for (a,b,cc,e),r,(u,v,s,t) in W:
        req(a<=b and cc<=e and r>0,'malformed box/radius')
        req(0<=u<v<=Px and 0<=s<t<=Py,'rectangle not a nondegenerate subset of closed cell')
        req(u>=b-r and v<=a+r and s>=e-r and t<=cc+r,'rectangle not in centre set')
        A,B,C,E=a*dx,b*dx,cc*dy,e*dy;req(A.denominator==B.denominator==C.denominator==E.denominator==1)
        A,B,C,E=int(A),int(B),int(C),int(E)
        mass=F(0)
        # x-shifts k with some atom x+k*PX in [A,B]: x in [A-k*PX, B-k*PX] ∩ [0,PX)
        for k in range(A//PX-1, B//PX+1):
            lo=bisect.bisect_left(sx,A-k*PX);hi=bisect.bisect_right(sx,B-k*PX)
            for idx in range(lo,hi):
                i=order[idx];y=ys[i]
                # number of j with C <= y+j*PY <= E
                nj=(E-y)//PY-(-((y-C)//PY))+1  # floor((E-y)/PY) - ceil((C-y)/PY) + 1
                if nj>0: mass+=nj*ms[i]
        slack=mass-4*lam*r*r
        req(slack>0,'witness lacks strict mass margin')
        minslack=slack if minslack is None else min(minslack,slack)
        rects.append((u,v,s,t))
    # union area: integer-scaled slab sweep
    gx=math.lcm(*(q.denominator for R in rects for q in R[:2]));gy=math.lcm(*(q.denominator for R in rects for q in R[2:]))
    IR=[(int(u*gx),int(v*gx),int(s*gy),int(t*gy)) for u,v,s,t in rects]
    cuts=sorted({z for R in IR for z in R[:2]})
    starts={};ends={}
    for k,R in enumerate(IR): starts.setdefault(R[0],[]).append(k);ends.setdefault(R[1],[]).append(k)
    active=set();area=0
    for x0,x1 in zip(cuts,cuts[1:]):
        for k in ends.get(x0,()): active.discard(k)
        for k in starts.get(x0,()): active.add(k)
        if not active: continue
        iv=sorted((IR[k][2],IR[k][3]) for k in active);L=0;cs,ce=iv[0]
        for s0,t0 in iv[1:]:
            if s0>ce: L+=ce-cs;cs,ce=s0,t0
            elif t0>ce: ce=t0
        L+=ce-cs;area+=(x1-x0)*L
    Area=F(area,gx*gy);q=lam*Area/total
    out={'result':'PASS','ratio':str(q),'ratio_float':float(q),'area':str(Area),'mass':str(total),'atoms':len(pts),'witnesses':len(W),'min_slack':str(minslack),'sha256':hashlib.sha256(raw).hexdigest()}
    if claim is not None:
        out['claim']=str(claim)
        if not q>claim: out['result']='FAIL';out['error']='ratio not above claim'
    return out
if __name__=='__main__':
    try: o=main()
    except (Bad,KeyError,ValueError) as e: o={'result':'FAIL','error':str(e)}
    print(json.dumps(o));sys.exit(0 if o['result']=='PASS' else 1)
