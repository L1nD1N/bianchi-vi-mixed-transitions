"""Independent exact polynomial checks. No floating point substitutions."""
import sympy as sp

results = []
def check(label, expr):
    parts = list(expr) if isinstance(expr, sp.MatrixBase) else [expr]
    for e in parts:
        reduced=sp.factor(sp.cancel(e))
        if reduced != 0:
            raise AssertionError(f'{label}: {reduced}')
    print('ok  ', label)
    results.append(label)

x,z,r,b,n,a,m,u,v,l,H,E=sp.symbols('x z r b n a m u v l H E')
rho=n**2+a**2
W0=r*r+b*b+rho
gauss=(x*x+x*z+z*z)/3+W0-1
cod=x*a+2*b*n
F=sp.Matrix([2*rho*x-6*b*b+8*n*n,2*rho*z+6*r*r-4*n*n-3*a*a,
 (2*rho-x-2*z)*r,(2*rho+2*x+z)*b-4*n*a,(-2+2*rho-2*x)*n+3*b*a,(2*rho+z-2)*a])
def dt(g):
    return sp.Matrix([g]).jacobian([x,z,r,b,n,a]).dot(F)
check('Gauss propagation',dt(gauss)-4*rho*gauss+a*cod)
check('Codazzi propagation',dt(cod)-(4*rho+z-2)*cod)
dm=x+2*z-2*rho
du=-2*x-z-2*rho+2*E
dv=2+2*x-2*E
dl=2-z-2*rho
check('u rate from B^2',dt(b*b+a*a)+2*du.subs(E,a*a/(a*a+b*b))*(b*b+a*a)+4*a*cod)
check('v rate',dl-du-dv)
check('slow clock',dm+2*dl+6*rho-4-x)
check('height', (dm+2*du)/3+dv/2-(1-2*rho+E/3))
I=(2-z)*m/6+l/2+(1+x)*u/6
dI=dt(I)+sp.diff(I,m)*dm+sp.diff(I,l)*dl+sp.diff(I,u)*du
defect=-(r*r+a*a/6)*m-(b*b+4*a*a/3)*u-rho*(l-u)+W0-rho*(6+x-z)/3+(1+x)*E/3
check('weighted support',dI-2*rho*I-defect+gauss)
check('frame speed',dt(x+2*z)-2*rho*(x+2*z)-12*r*r+6*(a*a+b*b))
check('mixed speed',dt(2+2*x)-2*rho*(2+2*x)-12*n*n+4*a*a+12*b*b)
# Direct differentiation of the reconstructed six observables.
B,c,s,Z=sp.symbols('B c s Z')
R=sp.sqrt(3)
variables=[r,B,H,c,s,Z]
D=c*c*(s*s+B*B)
yprime=2*H-4*s
derivatives=sp.Matrix([(2*D-2*R*Z)*r, -B*(3*s*H-R*Z-2*D+2*c*c),
 c*c*yprime,-c*H*yprime,2*(D-c*c)*s+3*B*B*H,2*D*Z+2*R*r*r-R*B*B])
Q=sp.Matrix([-2*s*H,R*Z+s*H,r,B*H,s*c,B*c])
subst=dict(zip([x,z,r,b,n,a],Q))
def red(expr):
    return sp.rem(sp.expand(expr),c*c+H*H-1,c)
check('smooth lift: field match',(Q.jacobian(variables)*derivatives-F.subs(subst,simultaneous=True)).applyfunc(red))
check('smooth lift: norm',red(gauss.subs(subst,simultaneous=True)-(r*r+B*B+Z*Z+s*s-1)))
check('smooth lift: shear constraint',cod.subs(subst,simultaneous=True))
# Density via the global coordinates, independently of the angular chart.
U,V,T,lm=sp.symbols('U V T lm')
k=-2*V*T
M=1+(k*k+k*U+U*U)/3+V*V+T*T+lm*lm
fieldA=sp.Matrix([-U*U+6*lm*lm-4*T*T-3,2*k*V-4*T,(-2*k-U)*T+3*V,(-k-3*U)*lm])
check('mass variation',sp.Matrix([M]).jacobian([U,V,T,lm]).dot(fieldA)+2*U*M)
check('log-coordinate divergence',fieldA.jacobian([U,V,T,lm]).trace()-fieldA[3]/lm+3*U)
# Exact Lorentz identities in wall coordinates.
G=sp.Matrix([[0,2,2],[2,4,4],[2,4,3]])/12
ht=sp.Matrix([[2,4,3]])/6
P=sp.Matrix([x+2*z,-2*x-z,2+2*x])
X=sp.Matrix([m,u,v])
check('time component',(ht*P)[0]-1)
check('null condition',P.dot(G*P)-1+(x*x+x*z+z*z)/3)
check('ray support',X.dot(G*P)-I.subs(l,u+v))
walls=[sp.Matrix([[-1,0,0],[1,1,0],[0,0,1]]),
       sp.Matrix([[1,1,0],[0,-1,0],[0,2,1]]),
       sp.Matrix([[1,0,0],[0,1,2],[0,0,-1]])]
for j,g in enumerate(walls):
    check('Lorentz reflection '+str(j+1),g.T*G*g-G)
    check('involution '+str(j+1),g*g-sp.eye(3))
p,t=sp.symbols('p t')
hp=lambda p,t:sp.Matrix([p*p+t*t-1,1+2*p,-2*p])
check('projective square',hp(p,t).dot(G*hp(p,t))-t*t/3)
check('inversion',walls[0]*hp(p,t)-(p*p+t*t)*hp(p/(p*p+t*t),t/(p*p+t*t)))
check('left side',walls[1]*hp(p,t)-hp(-1-p,t))
check('right side',walls[2]*hp(p,t)-hp(-p,t))
terminal=hp(sp.Rational(2,5),0)
check('incidence',terminal/(ht*terminal)[0]-sp.Matrix([-21,45,-20])/13)
# Exact projective velocity and angular coframe for each generator; p,q
# here are real boundary coordinates, d(angle)/dp=sqrt(3)/(1+p+p^2).
q=sp.symbols('q')
norm=lambda p:p**2+p+1
null=lambda p:hp(p,0)*3/norm(p)
chord=lambda p,q:null(p).dot(G*null(q))
for j,gamma in enumerate([lambda x:1/x,lambda x:-1-x,lambda x:-x]):
    g=walls[j]
    d=lambda x:(ht*g*null(x))[0]
    check('velocity '+str(j+1),g*null(p)-d(p)*null(gamma(p)))
    check('angular derivative '+str(j+1),sp.diff(gamma(p),p)*norm(p)/norm(gamma(p))+1/d(p))
    check('chord '+str(j+1),chord(gamma(p),gamma(q))-chord(p,q)/(d(p)*d(q)))
    w0=chord(p,q)
    w1=chord(gamma(p),gamma(q))
    check('neutral form '+str(j+1),-sp.diff(d(p),p)/d(p)-sp.diff(w1,p)/w1+sp.diff(w0,p)/w0)
# Finite cut at the signed curvature passage, independent of the
# asymptotic unit-chord parametrization. The letter h denotes |H| on the
# endpoints, w the incoming signed sine and z0 its cosine.
h,w,z0,xi = sp.symbols("h w z0 xi",real=True)
den=4-4*h*w+h**2
boost=(4-h**2)/den
omega=(4*h-(4+h**2)*w)/den
F0=1-z0**2*xi**2
prod=2-(2-h*w)*xi
mass=F0-prod**2
def unit(expr):
    num, div=sp.fraction(sp.cancel(expr))
    return sp.rem(num,z0**2+w**2-1,z0)/div
check('finite cut: product transport', sp.diff(prod,xi)*xi-(prod-2))
check('finite cut: normalized mass',unit(mass-(1-h*h)*F0-den*(xi-1)*(boost-xi)))
check('finite cut: exit norm',unit((boost*z0)**2+omega**2-1))
check('finite cut: exit sheet',prod.subs(xi,boost)-h*omega)
check('finite cut: normal speed',h-2*omega-boost*(2*w-h))
check('finite cut: logarithmic time',boost-1-2*h*(2*w-h)/den)
check('finite cut: signed angle tangent 1',unit(sp.diff(boost,w)*z0*z0-boost*w-boost*omega))
check('finite cut: signed angle tangent 2',sp.diff(omega,w)+boost**2)
check('finite cut: mass transport',sp.diff(F0,xi)*xi*2*mass-4*(F0-1)*mass)
check('finite cut: reflection limit',boost.subs(h,1)*(1+2*(1-2*w)/3)-1)
check('finite cut: reflection component',-2*omega.subs(h,1)+4-boost.subs(h,1)*(4-2*w))
print('Exact algebra checks passed:',len(results))

