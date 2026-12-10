import numpy as np
rng=np.random.default_rng(1)
def R_e2a(us,lm=0.10,lp=0.05,n=20000):
    # w lognormal: median 0.01, 5-95% 0.001-0.035 -> sigma from upper/lower avg
    s=(np.log(0.035/0.01)+np.log(0.01/0.001))/2/1.645
    w=np.exp(np.log(0.01)+s*rng.standard_normal(n))
    b=np.clip(w/(0.41*us),0.2,11.7); G=np.clip(8*0.072/(1000*us**2)*(lm+lp)/(lm*lp),2.5,75.1)
    C=1/(1+6.66*np.exp(-b/0.64)*np.exp(-G/2.37)); return 1/C.mean()
sites=[('Oswald Waal',3.5,1.1e-4,None),('Oswald IJssel',3.2,1.0e-4,None),('Oswald Boven-Rijn',4.8,1.1e-4,None),('Vriend Lobith',6.0,1.1e-4,None),
       ('Meuse u*2.9',None,None,0.029),('Meuse u*4.3',None,None,0.043),('Meuse u*7.6',None,None,0.076)]
for name,h,S,us in sites:
    us=us or np.sqrt(9.81*h*S)
    print(f"{name:20s} u*={us:.3f}  R_E2a(10x5cm)={R_e2a(us):.2f}  R_E2a(5x2.5cm)={R_e2a(us,0.05,0.025):.2f}  R_E2a(20x10cm)={R_e2a(us,0.2,0.1):.2f}")
