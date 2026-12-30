"""Diagnostic for the complete 3 x 3 differential of a section map.

Integrate the five log-chart coordinates, the Jacobian exponent and
three actual first variations. Project variations at the moving crossing.
Use the CSV produced by check_blocks.py as the deterministic input list.
None of the floating-point outputs is a hypothesis in the proof.
"""
import csv
import math
import numpy as np
from scipy.integrate import solve_ivp
from check_blocks import R3, HT, unit, angle, ideal, to_exact, vals, OUT

GRAM = np.array([[0,2,2],[2,4,4],[2,4,3]],dtype=float)/12

def duvec(p):
    z,s = math.cos(p), math.sin(p)
    return np.array([-2*R3*s, 3*z+R3*s, -4*z])

def lift(w,p):
    """Three columns use the basis dual to alpha, beta, omega at fixed h."""
    P=unit(p)
    J=w@GRAM@P
    h=HT@w
    step=(w@GRAM@w)/(2*J)
    lam=h-step
    Q=(w-step*P)/lam
    q=angle(Q)
    assert np.linalg.norm(Q-unit(q))<1e-9
    C=1-math.cos(p-q)
    assert abs(J-lam*C)<1e-8
    dW=np.column_stack([step*duvec(p),
        lam*(C*duvec(q)+math.sin(p-q)*(Q-P)),lam*(Q-P)])
    assert np.linalg.norm(HT@dW)<1e-8
    return dW, np.array([1.,0.,0.]), J

def initial(w,p,sign,T):
    dW,dp,J=lift(w,p)
    a=to_exact(w*T,p,sign)
    m,u,y,Z,s,S=a
    dm,du,dv=dW*T
    dy=dv/math.tanh(y)
    R,B=math.exp(-2*m),math.exp(-2*u)
    mult=(R*dm+B*du)/(Z*Z+s*s)
    dZ=Z*mult-sign*s*dp
    ds=s*mult+sign*Z*dp
    return np.r_[a,np.vstack([dm,du,dy,dZ,ds]).ravel()], J

def varfield(t,Y):
    m,u,y,Z,s,_=Y[:6]
    dm,du,dy,dZ,ds=Y[6:].reshape(5,3)
    H=math.tanh(y)
    a=math.exp(-abs(y))
    E=(2*a/(1+a*a))**2
    R,B=math.exp(-2*m),math.exp(-2*u)
    rho=(s*s+B)*E
    dH=E*dy
    dE=-2*H*dH
    dR,dB=-2*R*dm,-2*B*du
    drho=E*(2*s*ds+dB)+(s*s+B)*dE
    f=np.array([2*R3*Z-2*rho, 3*s*H-R3*Z-2*rho+2*E, 2*H-4*s,
          2*rho*Z+2*R3*R-R3*B, 2*(rho-E)*s+3*B*H,2*rho])
    dF=np.array([2*R3*dZ-2*drho,
          3*(H*ds+s*dH)-R3*dZ-2*drho+2*dE, 2*dH-4*ds,
          2*drho*Z+2*rho*dZ+2*R3*dR-R3*dB,
          2*(drho-dE)*s+2*(rho-E)*ds+3*dB*H+3*B*dH])
    return np.concatenate([f,dF.ravel()])

def section_gradient(Y):
    return np.array([HT[0],HT[1], HT[2]*math.tanh(Y[2]),0.,0.])

def shoot(row):
    w=np.array([float(row[k]) for k in ['m','u','v']])
    p=float(row['p'])
    sign=int(row['start_sheet'])
    T=int(row['T'])
    A,Jin=initial(w,p,sign,T)
    h=(HT@w+1)*T
    def stop(t,Y):
        return HT@vals(Y[:6])[0]-h
    stop.terminal=True
    ans=solve_ivp(varfield,(0,3*T),A,method='DOP853',rtol=9e-14,atol=2e-14,
                  events=stop,max_step=4.0)
    assert ans.success and len(ans.t_events[0])==1
    Y=ans.y[:,-1]
    normal=section_gradient(Y)
    f=varfield(0,Y)[:5]
    speed=normal@f
    speed_i=section_gradient(A)@varfield(0,A)[:5]
    assert speed>.95 and speed_i>.95
    # Subtract elapsed-time variation to compare at the specified height.
    W=Y[6:].reshape(5,3)
    W=W-np.outer(f,normal@W)/speed
    m,u,y,Z,s,S=Y[:6]
    dm,du,dy,dZ,ds=W
    out,pout,H,E=vals(Y[:6])
    dd=(1 if y>0 else -1)*(Z*ds-s*dZ)/(Z*Z+s*s)
    dW,dp,Jout=lift(out/T,pout)
    M=np.linalg.solve(np.vstack([dW[:2,:],dp]),np.vstack([dm/T,du/T,dd]))
    _,_,D,word,_,g=ideal(w,p,1)
    sigma=round(np.linalg.det(g))
    target=np.diag([sigma*D,sigma/D,1])
    err=M-target
    # Flow Jacobian on the sections, with their normal speeds and
    # J^2 / abs(tanh y) times the coframe volume.
    pred=math.exp(2*S)*(Jin/Jout)**2*abs(H/math.tanh(A[2]))*speed_i/speed
    jac=abs(np.linalg.det(M)/pred-1)
    norm=np.linalg.norm(err,ord=np.inf)
    assert np.isfinite(norm) and jac < 2e-5
    return dict(case=row['case'],word=word,T=T,C1_error=norm,
                scaled_error=norm*T,flux_rel_error=jac,
                **{f'err_{i+1}{j+1}':err[i,j] for i in range(3) for j in range(3)})

if __name__=='__main__':
    with (OUT/'block-checks.csv').open() as f:
        rows=[shoot(row) for row in csv.DictReader(f)]
    with (OUT/'variation-checks.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    for row in rows:
        print('{case:6} {T:5}   error {C1_error:.8g}   T*error {scaled_error:.8g}   flux {flux_rel_error:.3g}'.format(**row))
    for label in sorted({r['case'] for r in rows}):
        seq=[r['C1_error'] for r in rows if r['case']==label]
        assert all(b < a for a,b in zip(seq,seq[1:]))
    print('All sampled errors decrease on this scale list.')

