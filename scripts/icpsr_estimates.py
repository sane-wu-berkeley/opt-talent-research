"""Independent numerical execution of the deposited no-covariate DiDs and controlled comparisons."""
import numpy as np
import pandas as pd
from icpsr_inputs import V1,CHECK,DATA,render

def series(frame,level,tag,measures,events=False):
    d=frame[frame.level==level]
    if d.empty:return [],[],[]
    if d.duplicated(['field','year']).any():raise ValueError('Field/year not unique')
    p=d.pivot(index=['field','cohort'],columns='year',values=measures)
    p=p.dropna(subset=[(v,y) for v in measures for y in range(2004,2024)])
    g=p.index.get_level_values('cohort').to_numpy();n=len(p)
    if not n:return [],[],[]
    items=[]
    for c in sorted(set(g)-{0}):
        for k in range(-4,7):
            y=int(c+k);base=int(y-1 if k<0 else c-1)
            if base<2004 or y>2023:continue
            tr=g==c
            ctrl=(g==0)|((g>max(y,c))&(base>=g-5)&(y<=g+6))
            if not ctrl.any():continue
            # With no covariates, panel DR reduces to a difference of mean changes.
            delta=np.column_stack([p[v][y]-p[v][base] for v in measures])
            at=delta[tr].mean(axis=0); ac=delta[ctrl].mean(axis=0)
            effect=at-ac; infl=np.zeros((n,len(measures)))
            infl[tr]=(delta[tr]-at)/tr.sum();infl[ctrl]=-(delta[ctrl]-ac)/ctrl.sum()
            items.append((int(c),k,tr,effect,infl))
    def aggregate(cells):
        weight=sum(mask.sum() for _,_,mask,_,_ in cells)
        b=sum(mask.sum()*coef for _,_,mask,coef,_ in cells)/weight
        inf=sum((mask.sum()*ifc+mask[:,None]*(coef-b))/weight for _,_,mask,coef,ifc in cells)
        return [(float(x),float(s)) for x,s in zip(b,np.sqrt((inf**2).sum(axis=0)))]
    post=[v for v in items if v[1]>=0]
    pooled=[[tag,level,v,n,len(set(g)-{0}),b,s] for v,(b,s) in zip(measures,aggregate(post))]
    cohorts=[];evs=[]
    for c in sorted(set(g)-{0}):
        single=[z for z in post if z[0]==c]
        for v,(b,s) in zip(measures,aggregate(single)):
            cohorts.append([tag,level,v,int(c),int(sum(g==c)),b,s])
    if events:
        for k in range(-4,7):
            cells=[z for z in items if z[1]==k]
            for v,(b,s) in zip(measures,aggregate(cells)):
                evs.append([tag,level,v,k,b,s])
    return pooled,cohorts,evs

def run():
    a=pd.read_stata(V1/'ipeds_cip_panel_ready.dta',convert_categoricals=False)
    a['field']=a.CIPCODE;a['level']=a.AWLEVEL;a['cohort']=a.cstreat.astype(int)
    extras=['black_t','hisp_t','white_t','asian_t','domestic_w','domestic_m','nra_m','nra_w','total_m','total_w']
    for col in ['domestic_w','domestic_m']:
        suffix=col[-1]
        a['asin_'+col]=np.arcsinh((a['total_'+suffix]-a['nra_'+suffix]).astype(float)).astype('float32')
    main=['nra_t','domestic_t','total_t']
    for v in main+extras:a[v+'_raw']=a[v] if v in a else np.nan
    for v in main+extras:a[v]=a['asin_'+v].astype(float)
    m=pd.read_parquet(CHECK/'classification.parquet')[['cip','cohort','literal_workbook']].rename(columns={'cip':'field','cohort':'historical'})
    local=pd.read_parquet(DATA/'national_degree_panel.parquet').query('year<=2023').rename(columns={'cip':'field'})
    # V1 supplies an independent check on the published total-degree aggregate definition.
    degrees=[3,5,7,9]
    by=['field','year']; columns=['total_t_raw','nra_t_raw']
    subtotal=a[a.level.isin(degrees)].groupby(by)[columns].sum().sort_index()
    official=a[a.level==12].set_index(by)[columns].sort_index()
    assert list(subtotal.index)==list(official.index)
    np.testing.assert_array_equal(subtotal.to_numpy(),official.to_numpy())
    total12=local[local.level.isin(degrees)].groupby(by,as_index=False)[['nr','total']].sum()
    local=pd.concat([local,total12.assign(level=12)],ignore_index=True)
    local['domestic']=local.total-local.nr
    out=[];coh=[];events=[]
    def add(d,tag,lev,ys=main,event=False):
        p,c,e=series(d,lev,tag,ys,event)
        out.extend(p);coh.extend(c);events.extend(e)
    for lev in [3,5,7,9,12]:
        add(a,'V1 as coded',lev,main+(extras if lev==12 else []),lev in [5,7])
    raw=a.merge(m,on='field',validate='m:1')
    # Verify identical field identities and awards for the headline timing-only comparison.
    for level in (3,5,7,9,12):
        sets=[]
        for frame in [raw,a]:
            counts=frame[frame.level==level].groupby('field').year.nunique()
            sets.append(set(counts[counts==20].index))
        assert sets[0]==sets[1]
    for lev in [3,5,7,9,12]:
        add(raw,'V1 common taxonomy',lev)
        add(raw.assign(cohort=raw.literal_workbook),'V1 workbook literal',lev)
        add(raw.assign(cohort=raw.historical),'V1 historical timing',lev)
    # Same field/year rows and historical cohort, allowing only the award counts to vary.
    common=raw.merge(local[['year','field','level','nr','total','domestic']],on=['year','field','level'],validate='1:1')
    common['cohort']=common.historical
    for lev in (3,5,7,9,12):add(common,'V1 matched counts',lev)
    both=common[['field','level','year','cohort']].copy()
    for v,col in zip(main,['nr','domestic','total']):both[v]=np.arcsinh(common[col].astype(float))
    for lev in (3,5,7,9,12):add(both,'NCES matched counts',lev)
    # Previous project specification, including one-to-one code moves and reversals filter.
    local['vintage']=np.select([local.year<2010,local.year<2020],[2000,2010],default=2020)
    elig=pd.read_parquet(DATA/'eligibility.parquet')
    z=local.rename(columns={'field':'cip'}).merge(elig,on=['vintage','cip'],validate='m:1')
    z=z[(~z.ambiguous)&(~z.reversal)&(z.c10!='')&~((z.level==5)&(z.field=='51.1401'))]
    z=z.groupby(['field','cohort','level','year'],as_index=False)[['nr','domestic','total']].sum()
    for v,col in zip(main,['nr','domestic','total']):z[v]=np.arcsinh(z[col].astype(float))
    for lev in (3,5,7,9,12):add(z,'NCES harmonized',lev)
    p=pd.DataFrame(out,columns=['Design','Level','Outcome','Balanced fields','Cohorts','ATT','SE'])
    c=pd.DataFrame(coh,columns=['Design','Level','Outcome','Cohort','Fields','ATT','SE'])
    e=pd.DataFrame(events,columns=['Design','Level','Outcome','Event time','ATT','SE'])
    for name,d in [('estimates',p),('cohorts',c),('events',e)]:
        d.to_parquet(CHECK/(name+'.parquet'),index=False)
    render('icpsr_pooled',p.round(4),'Group-size weighted post-treatment asinh contrasts. SE is an independent field influence-function calculation, including estimated group-share weights. V1 uses the authors’ stored Stata asinh values.')
    render('icpsr_cohort_effects',c[c.Outcome.isin(main)].round(4),'Nonresident, residual domestic and total awards. First-listed cohort varies by design. Levels 3, 5, 7, 9, 12 indicate associate’s, bachelor’s, master’s, pooled doctorate, total degrees.')
    render('icpsr_event_studies',e.round(4),'Annual bachelor’s and master’s estimates. Negative event times are adjacent-year placebo changes under legacy csdid defaults. Post periods use baseline year −1. Intervals can be formed as ATT ± 1.96 × SE.')
    pairs=common.groupby('level').apply(lambda t:pd.Series({'matched cells':len(t),'unequal total':(t.total_t_raw!=t.total).sum(),'unequal nonresident':(t.nra_t_raw!=t.nr).sum(),'sum absolute total difference':(t.total_t_raw-t.total).abs().sum()}),include_groups=False).reset_index()
    render('icpsr_count_comparison',pairs.astype(int),'Same raw code, degree, year and common taxonomy before balancing. Only levels available in both datasets appear.')
    return p
if __name__=='__main__':run()
