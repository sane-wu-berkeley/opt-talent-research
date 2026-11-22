"""National cohort-specific DiDs estimated from field changes and school-cell diagnostics."""
import numpy as np
from scipy.stats import t,chi2
import duckdb
from common import *

def national_models():
    raw=pd.read_parquet(DATA/'national.parquet')
    m=pd.read_parquet(DATA/'eligibility.parquet')
    raw['vintage']=np.select([raw.year<2010,raw.year<2020],[2000,2010],default=2020)
    a=raw.merge(m,on=['vintage','cip'],validate='m:1')
    a=a[~a.ambiguous & ~a.reversal & (a.c10!='')]
    # Degree qualifier ambiguous in the 2008 list. Omit from undergraduate contrasts.
    a=a[~((a.level==5)&(a.field=='51.1401'))]
    phd=a[a.rawlevel==17].assign(level=17)
    a=pd.concat([a[a.level.isin([5,7,9])],phd])
    rows=[];leads=[];support=[]
    for major in ['both','first']:
        b=a if major=='both' else a[a.major==1]
        b=b.groupby(['level','field','cohort','year'])[['nr','total']].sum(min_count=1).reset_index()
        b['other']=b.total-b.nr
        for lev,d in b.groupby('level'):
            for outcome in ['nr','other','total']:
                panel=d.pivot(index=['field','cohort'],columns='year',values=outcome)
                panel=np.arcsinh(panel);g=panel.index.get_level_values('cohort').to_numpy()
                for event in [2008,2011,2012,2016]:
                    for design in (['entry','duration'] if event==2016 else ['entry']):
                        treated=(g==event) if design=='entry' else (g==2008)
                        # Research doctorates were introduced during the period; do not infer an early baseline.
                        pre=event-1
                        if pre not in panel:continue
                        for control in (['never','early'] if event in (2011,2012) else ['never']):
                            ctrl=g==0 if control=='never' else g==2008
                            windows=[y for y in range(max(2004,event-4), min(2019,event+6)+1) if y in panel]
                            if not windows:continue
                            good=panel[windows].notna().all(axis=1).to_numpy()
                            if major=='both' and outcome=='nr':
                                support.append([lev,event,design,control,windows[0],windows[-1],sum(good&treated),sum(good&ctrl)])
                            if min(sum(good&treated),sum(good&ctrl))<2:continue
                            z=panel[windows].sub(panel[pre],axis=0)
                            tr=z.loc[good&treated];co=z.loc[good&ctrl]
                            precols=[y for y in windows if y<pre]
                            if precols:
                                diff=(tr[precols].mean()-co[precols].mean()).to_numpy()
                                cov=(tr[precols].cov()/len(tr)+co[precols].cov()/len(co)).to_numpy()
                                rank=np.linalg.matrix_rank(cov)
                                p=chi2.sf(diff@np.linalg.pinv(cov)@diff,rank) if rank else np.nan
                                leads.append([major,lev,outcome,event,design,control,len(tr),len(co),len(precols),rank,p])
                            for y in [*windows,'post']:
                                if y==pre:continue
                                v=[j for j in windows if j>=event] if y=='post' else [y]
                                x=tr[v].mean(axis=1);c=co[v].mean(axis=1)
                                est=x.mean()-c.mean(); aa=x.var()/len(x);bb=c.var()/len(c)
                                se=np.sqrt(aa+bb);df=(aa+bb)**2/(aa**2/(len(x)-1)+bb**2/(len(c)-1)) if se else np.inf
                                crit=t.ppf(.975,df)
                                rows.append([major,lev,outcome,event,design,control,str(y),len(x),len(c),est,se,est-crit*se,est+crit*se])
    est=pd.DataFrame(rows,columns='majors level outcome event design comparator period n_t n_c estimate se lower upper'.split())
    est.to_parquet(DATA/'national_results.parquet',index=False)
    lead=pd.DataFrame(leads,columns='majors level outcome event design comparator n_t n_c n_leads rank joint_p'.split())
    table('national_leads',lead.query("majors=='both'"),'Joint asymptotic Wald test of pre-event contrasts, baseline year −1. One independent cluster per field. Few treated clusters weaken inference.')
    table('national_did',est[est.period=='post'],'Mean of observed event-year through +6 changes relative to −1, truncated at 2019. Equal field weights. Standard errors from independent field trajectories. Welch intervals. Outcome unit is asinh awards.')
    table('national_events',est.query("majors=='both' and period!='post' and outcome=='nr'"),'Pointwise event estimates in asinh nonresident awards.')
    table('cohort_support',pd.DataFrame(support,columns='level event design comparator first last treated controls'.split()),'Fields observed in all listed years. Early = 2008 eligible. Never = no listing through 2016. Duration contrasts 2008 with never. Level 9 includes professional doctorates. Level 17 is research/scholarship doctorate.')
    # Literal 20-year observation requirement, raw code panel vs crosswalk, within listed benchmark years.
    bal=[]
    raw=raw[raw.year<=2023]
    for lev in (5,7,9):
        for order in ('first','both'):
            rr=raw[(raw.level==lev)&((raw.major==1) if order=='first' else True)]
            for key,z in [('raw CIP',rr),('harmonized',a[(a.year<=2023)&(a.level==lev)&((a.major==1) if order=='first' else True)])]:
                n=z.groupby('cip' if key=='raw CIP' else 'field').year.nunique()
                bal.append([lev,order,key,len(n),sum(n==20)])
    table('benchmark_balance',pd.DataFrame(bal,columns=['level','major order','field definition','observed','all 20 years']),'Author-style 2004–2023 panel balance, before event trimming. Harmonized column applies ambiguity, reversal and degree-qualifier filters.')
    return est

def database():
    con=duckdb.connect()
    con.execute('SET threads=3')
    con.read_parquet([str(DATA/'school'/f'{y}.parquet') for y in range(2010,2020)],union_by_name=True).create_view('school')
    return con

def school_cells():
    con=database()
    d=con.sql("""select UNITID as school,field,year,cohort,pre_nr,pre_stem,sum(nr) nr,sum(total)-sum(nr) as other
    from school where level=7 and c10<>'' and not ambiguous and not reversal
    group by all having count(nr)=count(*) and count(total)=count(*)""").df()
    d.to_parquet(DATA/'ma_cells.parquet',index=False)
    return d


def balanced_benchmark():
    """Independent unadjusted group-time contrasts with not-yet-listed controls and author's event trim."""
    raw=pd.read_parquet(DATA/'national.parquet')
    raw=raw[(raw.year<=2023)&raw.level.isin([5,7,9])]
    m=pd.read_parquet(DATA/'eligibility.parquet')
    raw['vintage']=np.select([raw.year<2010,raw.year<2020],[2000,2010],default=2020)
    raw=raw.merge(m,on=['vintage','cip'],validate='m:1')
    raw=raw[(~raw.ambiguous)&(~raw.reversal)&(raw.c10!='')]
    raw=raw[~((raw.level==5)&(raw.field=='51.1401'))]
    out=[]
    for major in ['both','first']:
        sub=raw if major=='both' else raw[raw.major==1]
        for level,b in sub.groupby('level'):
            z=b.pivot_table(index=['field','cohort'],columns='year',values='nr',aggfunc='sum').dropna()
            g=z.index.get_level_values('cohort').to_numpy()
            z=np.arcsinh(z)
            for cohort in [2008,2011,2012]:
                influences=[];est=[]
                for yr in range(cohort,cohort+7):
                    base=cohort-1
                    treated=g==cohort
                    # Original code retains treated controls only if both base and comparison
                    # observations survive their cohort-specific event-time trimming.
                    control=(g==0)|((g>yr)&(base>=g-5)&(yr<=g+6))
                    y=(z[yr]-z[base]).to_numpy()
                    a=y[treated];c=y[control]
                    if min(len(a),len(c))<2:continue
                    estimate=a.mean()-c.mean()
                    influence=np.zeros(len(g))
                    influence[treated]=(a-a.mean())/np.sqrt(len(a)*(len(a)-1))
                    influence[control]=-(c-c.mean())/np.sqrt(len(c)*(len(c)-1))
                    est.append(estimate);influences.append(influence)
                if est:out.append([major,level,cohort,int(treated.sum()),len(est),np.mean(est),np.linalg.norm(np.mean(influences,axis=0))])
    table('balanced_not_yet_did',pd.DataFrame(out,columns='majors level cohort treated post_years estimate se'.split()),'20-year balanced harmonized field panel, 2004–2023. Mean of seven group-time DiDs for nonresident awards, baseline −1, using available never and not-yet-listed controls. Field influence contributions are averaged before computing the SE. This is an independent benchmark with documented policy lists and weights.')


def list_sensitivity():
    source=pd.read_parquet(DATA/'national.parquet')
    m=pd.read_parquet(DATA/'eligibility.parquet')
    a=source[(source.year<=2019)&(source.level.isin([5,7,9]))].copy()
    a['vintage']=np.where(a.year<2010,2000,2010)
    a=a.merge(m,on=['cip','vintage'],validate='m:1')
    a=a[(~a.ambiguous)&(~a.reversal)&(a.c10!='')&~((a.level==5)&(a.field=='51.1401'))]
    broad=(a.c00.str[:2].isin(['11','14','15','26','27','29','40','41'])&~a.c00.str.startswith('11.06'))|a.c00.isin(['51.1401','52.1304'])
    results=[]
    for sample,d in [('all fields',a),('omit disputed',a[broad==a.s08])]:
        for level,b in d.groupby('level'):
            p=b.pivot_table(index=['field','cohort'],columns='year',values='nr',aggfunc='sum')
            for event in (2008,2011,2012,2016):
                years=list(range(event-4,min(event+6,2019)+1)); z=np.arcsinh(p[years].dropna())
                diff=z.loc[:,event:].mean(axis=1)-z[event-1]
                g=z.index.get_level_values('cohort')
                x=diff[g==(2008 if event==2016 else event)];c=diff[g==0]
                if min(len(x),len(c))>=2:
                    results.append([sample,level,event,len(x),len(c),x.mean()-c.mean(),np.sqrt(x.var()/len(x)+c.var()/len(c))])
    table('list_definition_sensitivity',pd.DataFrame(results,columns='sample level event treated comparison estimate se'.split()),'Combined majors. Equal-weight national asinh nonresident awards, matched event windows. Omit disputed drops every lineage where the literal April family rule and September enumeration differ.')

if __name__=='__main__':
    list_sensitivity()
    balanced_benchmark()
    national_models()
    school_cells()
