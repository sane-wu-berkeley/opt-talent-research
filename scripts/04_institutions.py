"""Paired school-program contrasts, finance heterogeneity and reclassification screens."""
import numpy as np
from scipy.stats import t
import duckdb
from common import *

def absorb(a,keys):
    """Alternating projections for categorical fixed effects in changes."""
    v=a.copy()
    for _ in range(1500):
        old=v.copy()
        for g in keys:
            count=np.bincount(g)
            means=np.column_stack([np.bincount(g,weights=x)/count for x in v.T])
            v-=means[g]
        if np.max(np.abs(v-old))<1e-9: return v
    raise RuntimeError('FE absorption did not converge')

def fit(d,regressors,fe,outcome,term):
    cols=list(dict.fromkeys(['school','field','family',outcome,*regressors,*fe]))
    d=d[cols].dropna()
    groups=[pd.factorize(d[k])[0] for k in fe]
    xx=d[regressors].to_numpy(float)
    if not groups: xx=np.column_stack((xx,np.ones(len(d))))
    z=absorb(np.column_stack((d[outcome],xx)),groups)
    yy=z[:,0];x=z[:,1:]
    if np.linalg.matrix_rank(x)<x.shape[1]:raise ValueError('unidentified: '+term)
    bread=np.linalg.inv(x.T@x);b=bread@x.T@yy
    u=yy-x@b;w=(x@bread[:,regressors.index(term)])*u
    def variance(ids):
        g,labels=pd.factorize(ids);n=len(labels)
        return np.bincount(g,weights=w).dot(np.bincount(g,weights=w))*n/(n-1),n
    vf,nf=variance(d.field);vs,ns=variance(d.school)
    # One row per school and field after taking paired changes.
    assert not d.duplicated(['school','field']).any()
    joint=vf+vs-(w@w)*len(w)/(len(w)-1)
    se=np.sqrt(joint) if joint>=0 else np.nan
    crit=t.ppf(.975,min(ns,nf)-1)
    e=b[regressors.index(term)]
    return [e,se,np.sqrt(vf),e-crit*se,e+crit*se,len(w),nf,ns]

def paired(d,pre,post):
    """Require observed outcome in every specified year; equal weight per continuing cell."""
    def avg(years):
        q=d[d.year.isin(years)].groupby(['school','field'])
        return q[['anr','aother']].mean()[q.size()==len(years)]
    change=(avg(post)-avg(pre)).dropna().reset_index()
    change['gap']=change.anr-change.aother
    attrs=d[['school','field','pre_nr','pre_stem','cohort']].drop_duplicates()
    change=change.merge(attrs,validate='1:1');change['family']=change.field.str[:2]
    return change

d=pd.read_parquet(DATA/'ma_cells.parquet')
d['anr']=np.arcsinh(d.nr);d['aother']=np.arcsinh(d.other)
windows={'2015 jump':([2014],[2015]),'2016 transition':([2015],[2016]),'post':([2012,2013,2014],[2017,2018,2019]),'placebo':([2011,2012],[2013,2014])}
names='estimate se_two_way se_cip lower upper cells fields schools'.split()
res=[];hr=[];bal=[];shares=[]

cv=pd.read_parquet(DATA/'covariates.parquet')
def exposure(years):
    z=cv[cv.year.isin(years)].copy()
    z['tuition_dependence']=z.tuition/z.revenues.where(z.revenues>0)
    z['capacity']=np.arcsinh(z.endowment/z.expenses.where(z.expenses>0))
    # Only comparable separate reporters for assigning institution finance.
    z=z[z.PRCH_F.astype(str).str.strip().eq('-2')]
    g=z.groupby('UNITID')
    stable=g.size().eq(len(years))&g.form.nunique().eq(1)&g.CONTROL.nunique().eq(1)
    ex=g[['capacity','tuition_dependence']].mean().where(g[['capacity','tuition_dependence']].count()==len(years))
    ex=ex.loc[stable].join(g[['form','CONTROL','carnegie']].last())
    ex.index.name='school'
    return ex
for window,(pre,post) in windows.items():
    change=paired(d,pre,post)
    for selection in ['all eligible','early vs pooled','early vs never']:
        q=change[change.cohort.isin([0,2008])].copy() if selection=='early vs never' else change.copy()
        q['eligible']=(q.cohort>0 if selection=='all eligible' else q.cohort==2008).astype(float)
        q['exposure_interaction']=q.eligible*q.pre_nr
        for spec,fe in [('simple',[]),('field',['family']),('school',['school']),('both',['family','school']),('exposure',['family','school'])]:
            for outcome in ['gap','anr','aother']:
                regressors=['eligible','exposure_interaction'] if spec=='exposure' else ['eligible']
                # Center exposure at the analysis sample mean for a comparable main effect.
                if spec=='exposure':q['exposure_interaction']=q.eligible*(q.pre_nr-q.pre_nr.mean())
                res.append([window,selection,spec,outcome,*fit(q,regressors,fe,outcome,'eligible')])
    if window not in ('post','placebo'):continue
    # Placebo covariates measured before 2013. Construct STEM and NR shares for this window independently.
    ex=exposure([2010,2011,2012] if window=='placebo' else [2012,2013,2014])
    q=change[change.cohort.isin([0,2008])].merge(ex,on='school',how='left')
    q['eligible']=(q.cohort==2008).astype(float)
    if window=='placebo':
        # Match the main baseline's degree scope using only pre-placebo annual files.
        con=duckdb.connect()
        con.read_parquet([str(DATA/'school'/f'{y}.parquet') for y in (2010,2011,2012)],union_by_name=True).create_view('p')
        shares12=con.sql("""select UNITID school, sum(case when s12 then total else 0 end)/nullif(sum(total),0) stem
         from p where level in (3,5,7,9) group by UNITID having count(distinct year)=3 and count(s12)=count(*)""").df()
        q['pre_stem']=q.school.map(shares12.set_index('school').stem)
    # Standardize by institution, within control and finance form. Keep one estimate per dimension.
    for var in ('capacity','tuition_dependence','pre_stem'):
        schools=q[['school',var,'CONTROL','form','carnegie','pre_nr']].drop_duplicates('school').dropna(subset=[var,'CONTROL','form'])
        by=schools.groupby(['CONTROL','form'])[var]
        schools['z']=(schools[var]-by.transform('mean'))/by.transform('std').replace(0,np.nan)
        r=q.merge(schools[['school','z']],on='school').dropna(subset=['z'])
        r['heterogeneity']=r.eligible*r.z
        for outcome in ('anr','aother','gap'):
            hr.append([window,var,outcome,*fit(r,['eligible','heterogeneity'],['school','family'],outcome,'heterogeneity')])
        if window=='post':
            schools=schools.dropna(subset=['z'])
            cuts=schools.z.quantile([.25,.75])
            for grp,ids in [('low',schools[schools.z<=cuts.iloc[0]]),('high',schools[schools.z>=cuts.iloc[1]])]:
                rs=r[r.school.isin(ids.school)]
                bal.append([var,grp,len(ids),ids[var].mean(),ids.pre_nr.mean(),(ids.CONTROL=='1').mean(),(ids.carnegie>0).mean(),rs.eligible.mean(),rs.anr.mean()])
                # Actual national shares with an all-reporting-school denominator, including entrants.
                sel=d[(d.cohort==2008)&d.year.isin([2014,2019])]
                for yr,k in sel.groupby('year'):
                    sub=k[k.school.isin(ids.school)]
                    shares.append([var,grp,yr,sub.nr.sum(),k.nr.sum(),sub.nr.sum()/k.nr.sum(),sub.other.sum()/k.other.sum()])
r=pd.DataFrame(res,columns=['window','selection','spec','outcome',*names])
r.to_parquet(DATA/'school_results.parquet',index=False)
table('school_sensitivities',r,'First-major MA cells observed in every indicated year. Outcomes are changes in asinh nonresident (anr), other (aother), and their difference (gap). Baseline level FE cancel in differences. Field and school effects in changes allow family-by-period and school-by-period shocks. Unweighted cells. CR standard errors use school and CIP, with one-way CIP as a sensitivity.')
h=pd.DataFrame(hr,columns=['window','dimension','outcome',*names]);h.to_parquet(DATA/'finance_results.parquet',index=False)
table('finance_interactions',h,'Coefficient on 2008-eligible × one within-sector SD of baseline characteristic in the school-cell change. School and broad-field effects in changes. Controls have no eligibility through 2016. Capacity = asinh(endowment / expenses). Tuition dependence = tuition / total revenue.')
table('institution_balance',pd.DataFrame(bal,columns='dimension group institutions mean_exposure pre_nr_share public_share classified_share eligible_cell_share mean_change_nr'.split()),'Top and bottom sector-standardized quartiles of schools in the continuing-cell sample. Values are descriptive.')
table('institution_shares',pd.DataFrame(shares,columns='dimension group year group_nr all_nr share_nr share_other'.split()),'Shares of all observed first-major MA awards in 2008-eligible fields in the fixed 2010 classification. Quartile membership fixed at baseline in regression-eligible institutions.')

# Screen for opposing movements at the school × broad field level. An empty category remains missing.
diag=[]
for digits in (2,4):
    q=d.copy();q['family']=q.field.str.replace('.','',regex=False).str[:digits]
    for event,treated in [(2011,[2011]),(2012,[2012]),(2016,[2008,2011,2012])]:
        q['T']=q.nr.where(q.cohort.isin(treated));q['C']=q.nr.where(q.cohort==0)
        q['all_awards']=q.nr+q.other
        group=q.groupby(['school','family','year'])
        z=group[['T','C','nr','all_awards']].sum(min_count=1).reset_index()
        for yr in range(max(2011,event-2),min(2019,event+3)+1):
            kw=['school','family']
            left=z[z.year==yr-1].set_index(kw);right=z[z.year==yr].set_index(kw)
            diff=(right-left).dropna(subset=['T','C','nr','all_awards'])
            flag=(diff['T']>=5)&(diff.C<=-5)
            cand=diff[flag]
            diag.append([event,digits,yr,len(diff),len(cand),int((cand.all_awards==0).sum()),int((cand.all_awards.abs()<=2).sum()),sum(cand.nr==0),cand['T'].sum(),(-cand.C).sum(),cand.all_awards.sum()])
table('recoding_screen',pd.DataFrame(diag,columns='event digits year comparable opposing all_flat all_within_2 nr_flat eligible_gain comparison_loss net_all_awards'.split()),'Both groups must have observed rows in both years. Screen requires ≥5 additional nonresident awards in eligible fields and ≥5 fewer in never-listed fields. Totals include all groups in the broad field. For 2016 use previously designated fields. An offset is a candidate for follow-up, not proof of an administrative code change.')

# Attribute the national 2015 jump in the pilot's actual estimand to field contributions.
from math import log
yearly=d.groupby(['year',d.cohort.gt(0)])[['nr','other']].sum()
trend=[]
for yr in range(2012,2020):
    a=yearly.loc[(yr,True)];c=yearly.loc[(yr,False)]
    trend.append([yr,*a,*c,log(a.nr/a.other)-log(c.nr/c.other)])
trend=pd.DataFrame(trend,columns=['year','eligible nr','eligible other','comparison nr','comparison other','log relative odds'])
trend['annual change']=trend['log relative odds'].diff()
table('aggregate_jump',trend,'Revised-release first-major master’s awards in harmonized fields. Award-weighted national log relative odds. The 2012 observation starts the displayed series.')
z=d[d.year.isin([2014,2015])].groupby(['field','cohort','year']).nr.sum().unstack()
z['gain']=z[2015]-z[2014]
table('fields_2015',z.dropna().nlargest(12,'gain').reset_index().rename(columns={'field':'2010 field'}).assign(**{'2010 field':lambda x:'CIP '+x['2010 field']}),'Largest 2014–2015 nonresident award gains among fields observed in both years, all schools. Values include both volume changes and changes in participating schools.')

# Reconcile broad growth to continuing cells and changing institutional reporting coverage.
change=[]
for yr in [2015,2019]:
    sel=d[d.cohort>0].set_index(['school','field'])
    left=sel[sel.year==2014];right=sel[sel.year==yr]
    both=left.index.intersection(right.index)
    for outcome in ['nr','other']:
        cont=(right.loc[both,outcome]-left.loc[both,outcome]).sum()
        appear=right.loc[right.index.difference(left.index),outcome].sum()
        disappear=left.loc[left.index.difference(right.index),outcome].sum()
        net=right[outcome].sum()-left[outcome].sum()
        assert net==cont+appear-disappear
        change.append([2014,yr,outcome,net,cont,appear,disappear])
table('cell_accounting',pd.DataFrame(change,columns='base end outcome national_change continuing new_observed last_observed'.split()),'Fixed eligible MA fields. This identity compares observed endpoint records. The last column is subtracted. Program starts,closures and recoding require separate evidence.')

# Standardized differences in baseline characteristics among high/low exposure institutions.
b=exposure([2012,2013,2014])
q=paired(d,[2012,2013,2014],[2017,2018,2019])
b=b.join(q[q.cohort.isin([0,2008])].drop_duplicates('school').set_index('school')[['pre_nr','pre_stem']],how='inner')
b['public']=b.CONTROL.eq('1').astype(float)
balance=[]
for v in ['capacity','tuition_dependence','pre_stem']:
    by=b.groupby(['form','CONTROL'])[v]
    z=(b[v]-by.transform('mean'))/by.transform('std').replace(0,np.nan)
    hi=b[z>=z.quantile(.75)];lo=b[z<=z.quantile(.25)]
    for k in ['capacity','tuition_dependence','pre_stem','pre_nr','public']:
        h=hi[k].dropna();l=lo[k].dropna();sd=np.sqrt((h.var()+l.var())/2)
        balance.append([v,k,len(h),len(l),h.mean(),l.mean(),(h.mean()-l.mean())/sd if sd else np.nan])
table('baseline_differences',pd.DataFrame(balance,columns='sort covariate high_n low_n high_mean low_mean standardized_difference'.split()),'Unadjusted baseline differences between top and bottom within-accounting-sector standardized exposure quartiles. Each institution enters once. Pairwise complete cases.')

from ppml import run as count_event_study
count_event_study()
