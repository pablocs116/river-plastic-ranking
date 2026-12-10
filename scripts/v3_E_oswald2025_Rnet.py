import pandas as pd, numpy as np, sys
d=pd.read_excel(sys.argv[1]); d.columns=[str(c).strip() for c in d.columns]
d['depth_c']=pd.to_numeric(d['Waterdiepte [m]'],errors='coerce')
for c in ['Concentratie_Macro [n/m3]','Concentratie_Meso [n/m3]','Afvoer_Lobith_m3/s']: d[c]=pd.to_numeric(d[c],errors='coerce')
g=d.groupby(['Datum','Rivier','Locatie','Diepte_categorie']).agg(z=('depth_c','mean'),macro=('Concentratie_Macro [n/m3]','mean'),meso=('Concentratie_Meso [n/m3]','mean'),Q=('Afvoer_Lobith_m3/s','mean'),n=('monstercode','count')).reset_index()
w=g.pivot_table(index=['Datum','Rivier','Locatie'],columns='Diepte_categorie',values=['z','macro','meso','Q','n']).reset_index()
rows=[]
z0=0.01
for _,r in w.iterrows():
    zt,zm,zb=r[('z','boven')],r[('z','midden')],r[('z','onder')]
    if np.isnan([zt,zm,zb]).any(): continue
    out={}
    for hextra in (0.5,): 
      for dh in (-1,0,1):
        h=zb+hextra+dh if dh!=0 else zb+hextra
        if h<=zb+0.3: h=zb+0.3
        # layers (depth from surface): top [0,(zt+zm)/2], mid [.., (zm+zb)/2], bottom [.., h]
        b1,b2=(zt+zm)/2,(zm+zb)/2
        def ulog(a,bb,uniform=False):
            if uniform: return bb-a
            zz=np.linspace(a,bb,200); hb=h-zz; hb=np.clip(hb,z0*1.01,None)
            return np.trapezoid(np.log(hb/z0),zz)
        for uni in (False,True):
          for sz in ('macro','meso'):
            ct,cm,cb=r[(sz,'boven')],r[(sz,'midden')],r[(sz,'onder')]
            if not ct>0: continue
            tot=ct*ulog(0,b1,uni)+cm*ulog(b1,b2,uni)+cb*ulog(b2,h,uni)
            top=ct*ulog(0,1.0,uni)
            out[(sz,dh,uni)]=tot/top
    if not out: continue
    rows.append(dict(date=str(r[('Datum','')])[:10],river=r[('Rivier','')],site=r[('Locatie','')],
        z_top=zt,z_mid=zm,z_bot=zb,h_assumed=zb+0.5,Q_lobith=round(r[('Q','boven')]),
        n_top=r[('n','boven')],
        c_top_macro=r[('macro','boven')],c_mid_macro=r[('macro','midden')],c_bot_macro=r[('macro','onder')],
        R_net_macro=out.get(('macro',0,False)),R_net_macro_hlo=out.get(('macro',-1,False)),R_net_macro_hhi=out.get(('macro',1,False)),R_net_macro_uniform=out.get(('macro',0,True)),
        R_net_meso=out.get(('meso',0,False))))
o=pd.DataFrame(rows); o.to_csv(sys.argv[2],index=False,float_format='%.4g')
pd.set_option('display.width',250); print(o.drop(columns=['c_top_macro','c_mid_macro','c_bot_macro']).to_string())
for col in ['R_net_macro','R_net_macro_uniform','R_net_meso']:
    v=np.log10(o[col].dropna()); print(col,'n',len(v),'median',round(10**v.median(),2),'geo-mean',round(10**v.mean(),2),'IQR',np.round(10**v.quantile([.25,.75]).values,2))
