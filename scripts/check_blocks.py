"""Independent finite tests of the exact ODE against ideal reflected lines.

Only diagnostics. No numerical threshold is used by the paper.
Run from the root with Python, SciPy and NumPy.
"""
from pathlib import Path
import math
import csv
import json
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

R3 = math.sqrt(3.0)
MATS = np.array([[[-1,0,0],[1,1,0],[0,0,1]],
                 [[1,1,0],[0,-1,0],[0,2,1]],
                 [[1,0,0],[0,1,2],[0,0,-1]]], dtype=float)
HT = np.array([1/3, 2/3, 0.5])
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'evidence'
OUT.mkdir(exist_ok=True)

def unit(p):
    z0, s = math.cos(p), math.sin(p)
    return np.array([2*R3*z0, 3*s-R3*z0, 2-4*s])

def angle(vel):
    return math.atan2((2-vel[2])/4, vel[0]/(2*R3))

def support(pos,p):
    x,z = -2*math.sin(p), R3*math.cos(p)+math.sin(p)
    return np.dot(pos, [(2-z)/6, (4+x)/6, 0.5])

def ideal(pos,p,span):
    vel=unit(p)
    initial=pos.copy()
    initial_p=p
    gain=1.0
    elapsed=0.0
    logs=[]
    prod=np.eye(3)
    margin=min(pos)
    while True:
        candidates=[(-pos[k]/v,k) for k,v in enumerate(vel) if v<0]
        if not candidates:
            raise RuntimeError("no wall")
        travel,k=min(candidates)
        if travel > span-elapsed:
            pos=pos+(span-elapsed)*vel
            break
        pos=pos+travel*vel
        elapsed+=travel
        pos[k]=0
        margin=min(margin,min(np.delete(pos,k)),travel,-vel[k],abs(2-vel[2])/2)
        U=MATS[k]
        vel=U@vel
        scale=vel@HT
        gain/=scale
        vel/=scale
        prod=U@prod
        margin=min(margin,abs(2-vel[2])/2)
        logs.append(str(k+1)+('f' if k==2 and vel[2]>2 else ''))
        if len(logs)>100:
            raise RuntimeError("too many hits")
    assert abs(gain-support(pos,angle(vel))/support(initial,initial_p))<1e-8
    return pos,angle(vel),gain,''.join(logs),min(margin,min(pos)),prod

def to_exact(pos,angle_in,sign):
    m,u,v=pos
    y=sign*(v+math.log1p(math.sqrt(-math.expm1(-2*v))))
    norm=math.sqrt(1-math.exp(-2*m)-math.exp(-2*u))
    return np.array([m,u,y,norm*math.cos(angle_in),sign*norm*math.sin(angle_in),0.0])

def vals(V):
    m,u,y,Z,s,S=V
    H=math.tanh(y)
    e=math.exp(-abs(y))
    E=(2*e/(1+e*e))**2
    v=abs(y)+math.log1p(e*e)-math.log(2)
    return np.array([m,u,v]),math.atan2(s*math.copysign(1,y),Z),H,E

def flow(t,V):
    m,u,y,Z,s,S=V
    H=math.tanh(y)
    e=math.exp(-abs(y))
    E=(2*e/(1+e*e))**2
    R,B=math.exp(-2*m),math.exp(-2*u)
    rho=(s*s+B)*E
    return [2*R3*Z-2*rho, 3*s*H-R3*Z-2*rho+2*E, 2*H-4*s,
            2*rho*Z+2*R3*R-R3*B, 2*(rho-E)*s+3*B*H,2*rho]

def evolve(V,end,stop):
    stop.terminal=True
    ans=solve_ivp(flow,(0,end),V,method='DOP853',rtol=2e-13,atol=2e-14,
                  events=stop,max_step=.75)
    if not ans.success or len(ans.t_events[0])!=1:
        raise RuntimeError(ans.message)
    m,u,_,Z,s,_=ans.y
    drift=max(abs(Z**2+s**2+np.exp(-2*m)+np.exp(-2*u)-1))
    return ans.y[:,-1],drift

def leg(pos,p,sign,T,span):
    target=(HT@pos+span)*T
    def stop(t,V):
        return HT@vals(V)[0]-target
    V,drift=evolve(to_exact(pos*T,p,sign),2*T*(span+1),stop)
    P,A,_,_=vals(V)
    return P/T,A,1 if V[2]>0 else -1,drift,V[-1]

def diff(p,q):
    return math.atan2(math.sin(p-q),math.cos(p-q))

def tests():
    rng=np.random.default_rng(312902)
    cases={}
    for _ in range(6000):
        pos=rng.uniform(.10,.62,3)
        p=rng.uniform(-math.pi,math.pi)
        ref=ideal(pos,p,1)
        if ref[4]<.09:continue
        word=ref[3]
        if len(word)<3:continue
        flags=['flip' if '3f' in word else 'same' if '3' in word else 'frame']
        if len(word.replace('f',''))>=5:flags.append('long')
        if all(str(i) in word for i in [1,2,3]):flags.append('all')
        for k in flags:
            if k not in cases: cases[k]=(pos,p,ref)
        if len(cases)>=5: break
    assert {'flip','same','long','all'}.issubset(cases)
    rows=[]
    for j,(label,(pos,p,ref)) in enumerate(cases.items()):
        out,q,gain,word,margin,mat=ref
        print(label,'word',word,'margin',round(margin,3),'gain',round(gain,4),flush=True)
        for T in (128,512,2048):
            sign=(-1)**(j+int(math.log(T,4)))
            x,aa,end_sign,drift,S=leg(pos,p,sign,T,1)
            assert end_sign==sign*(-1)**word.count('f')
            small=1e-5
            plus=leg(pos,p+small,sign,T,1)
            minus=leg(pos,p-small,sign,T,1)
            slope=diff(plus[1],minus[1])/(2*small)
            jacerr=abs(slope/gain-np.linalg.det(mat))
            poserr=max(abs(x-out))
            jerr=abs(math.log(support(x,aa)/support(pos,p)/gain))
            angerr=abs(diff(aa,q))
            Serr=abs(S-math.log(gain))
            print(T,'T*pos',round(T*poserr,6),'T*deltaLogJ',round(T*jerr,6),
                  'angle',f'{angerr:.2g}','gradient',f'{jacerr:.2g}',flush=True)
            rows.append(dict(case=label,word=word,T=T,start_sheet=sign,end_sheet=end_sign,
               m=pos[0],u=pos[1],v=pos[2],p=p,margin=margin,ideal_D=gain,position=poserr,
               logJ=jerr,angle=angerr,angular_derivative_error=jacerr,S_error=Serr,
               constraint_error=drift))
    with (OUT/'block-checks.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    return rows

def corner():
    p=angle(np.array([-21/13,45/13,-20/13]))
    assert np.allclose(unit(p),[-21/13,45/13,-20/13])
    L=math.log(8)/2
    def evolve_to_cut(d):
        def stop(t,V):
            pos=vals(V)[0]
            return min(pos[0],pos[2])-L
        V,drift=evolve(to_exact([30+d,55,30-d],p,1),90,stop)
        pos,_,H,E=vals(V)
        return dict(offset=d,gap=pos[0]-pos[2],m=pos[0],v=pos[2],
                    strength=abs(V[4])*math.exp(-pos[0]-pos[2]),drift=drift)
    offset=brentq(lambda d:evolve_to_cut(d)['gap'],-26.,26.,xtol=1.e-12)
    sample=[evolve_to_cut(d) for d in (-26.,offset,26.)]
    assert sample[0]['gap']<0<sample[2]['gap']
    assert sample[1]['strength']>1./16 and abs(sample[1]['gap'])<1.e-8
    (OUT/'corner-check.json').write_text(json.dumps(sample,indent=2)+'\n')
    print('finite corner test',sample[1])

if __name__=='__main__':
    corner()
    rows=tests()
    for k in ['angle','angular_derivative_error','S_error','constraint_error']:
        print('max',k,max(r[k] for r in rows))

