import pandas as pd, numpy as np, sys
d=pd.read_csv(sys.argv[1],sep=';')
g=d.groupby(['Sample_Date','Position_Width','Position_Depth']).agg(c=('Concentration','mean'),n=('Pieces','sum'),Q=('Discharge','mean'),wl=('Waterlevel','mean')).reset_index()
w=g.pivot_table(index=['Sample_Date','Position_Width'],columns='Position_Depth',values=['c','n','Q','wl']).reset_index()
z0=0.01
def flux(a,b,h,uni):
    if uni: return b-a
    zz=np.linspace(a,b,200); return np.trapezoid(np.log(np.clip(h-zz,z0*1.01,None)/z0),zz)
rows=[]
for _,r in w.iterrows():
    try: cs,cm,cb=r[('c','SURF')],r[('c','MID')],r[('c','BOT')]
    except KeyError: continue
    if np.isnan([cs,cm,cb]).any() or not cs>0: continue
    out={}
    for h in (4.5,6.0,7.5):
        zt,zm,zb=0.5,h/2,h-0.6
        b1,b2=(zt+zm)/2,(zm+zb)/2
        for uni in (False,True):
            out[(h,uni)]=(cs*flux(0,b1,h,uni)+cm*flux(b1,b2,h,uni)+cb*flux(b2,h,h,uni))/(cs*flux(0,1,h,uni))
    rows.append(dict(date=r[('Sample_Date','')],bank=r[('Position_Width','')],Q=round(r[('Q','SURF')]),n_surf=r[('n','SURF')],n_mid=r[('n','MID')],n_bot=r[('n','BOT')],
      R=out[(6.0,False)],R_h45=out[(4.5,False)],R_h75=out[(7.5,False)],R_uniform=out[(6.0,True)]))
o=pd.DataFrame(rows); o.to_csv(sys.argv[2],index=False,float_format='%.4g'); print(o.to_string())
v=np.log10(o.R); print('n',len(v),'median',round(10**v.median(),2),'IQR',np.round(10**v.quantile([.25,.75]).values,2))
print(np.corrcoef(np.log10(o.Q),v))
