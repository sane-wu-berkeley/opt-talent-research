"""Annual, count-weighted master’s event study with the design review's fixed effects."""
import warnings
import numpy as np
from scipy.stats import chi2
import pyfixest as pf
from common import *

def run():
    d=pd.read_parquet(DATA/'ma_cells.parquet')
    d=d[d.year.between(2012,2019)&d.cohort.isin([0,2008])]
    a=d.melt(id_vars=['school','field','year','cohort'],value_vars=['nr','other'],var_name='group',value_name='awards')
    for name,keys in [('cell_group',['school','field','group']),('school_year_group',['school','year','group']),('field_year',['field','year'])]:
        a[name]=a.groupby(keys,sort=False).ngroup()
    terms=[]
    for y in range(2012,2020):
        if y==2014:continue
        term=f'event{y}'
        a[term]=((a.group=='nr')&(a.cohort==2008)&(a.year==y)).astype(int)
        terms.append(term)
    with warnings.catch_warnings(record=True) as logs:
        warnings.simplefilter('always')
        model=pf.fepois('awards ~ '+' + '.join(terms)+' | cell_group + school_year_group + field_year',
            data=a,vcov={'CRV1':'field'},iwls_maxiter=80,separation_check=['fe'])
    fit=model.tidy().reset_index().rename(columns={'Pr(>|t|)':'p value'})
    beta=model.coef().loc[terms].to_numpy()
    covariance=np.asarray(model._vcov)
    assert list(model.coef().index)==terms
    ipre=[terms.index(f'event{y}') for y in (2012,2013,2015)]
    lead=beta[ipre];vpre=covariance[np.ix_(ipre,ipre)]
    stat=float(lead@np.linalg.solve(vpre,lead)); pval=chi2.sf(stat,len(lead))
    weights=np.array([1/3 if k in ('event2017','event2018','event2019') else 0 for k in terms])
    sensitivity=[]
    for fraction in (0,.25,.5,.75,1):
        w=weights.copy(); w[terms.index('event2015')]-=4*fraction
        sensitivity.append([fraction,w@beta,np.sqrt(w@covariance@w)])
    table('trend_sensitivity',pd.DataFrame(sensitivity,columns=['fraction of 2015 drift','adjusted log contrast','cluster SE']),'Observed 2017–2019 mean versus 2014, less assumed annual differential drift equal to the specified fraction of the observed 2014–2015 change over an average four-year horizon. Linear sensitivity exercise. SE includes covariance with the measured drift.')

    table('count_event_study',fit,'Poisson pseudo-maximum likelihood. First-major MA counts by residency, clean 2008 cohort vs never. Reference 2014. Fixed effects for school × field × group, school × year × group, field × year. CIP-clustered intervals. Coefficients are log relative rates.')
    msgs=sorted(set(str(w.message).strip() for w in logs if 'deprecated' not in str(w.message).lower()))
    (TAB/'count_fit_diagnostics.md').write_text('# Count model diagnostics\n\nIndependent reconstruction. '
        +f'Input {len(a):,} group rows, including {(a.awards==0).sum():,} observed zeros. Fit retained {model._N:,} rows. Removed {len(a)-model._N:,} rows in total. Joint pre-reform Wald test (2012, 2013, 2015 vs 2014): chi-square(3) = {stat:.3f}, p = {pval:.5g}.\n\n'+'\n\n'.join(msgs)+'\n')
    fit.to_parquet(DATA/'ppml_results.parquet',index=False)
if __name__=='__main__':run()
