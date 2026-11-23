"""Stage 6. Historical indirect calibration and finite-fee experiments in 2024 $k."""
import argparse
import os
from dataclasses import replace
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit, ndtr, ndtri
from scipy.stats import norm
import yaml

from calibration_inputs import RAW, REGIMES, public_inputs
from common import AUD, FIG, ROOT, table

sys.path.insert(0,str(ROOT/'theory'))
import model_reference as ref

os.environ.setdefault('SOURCE_DATE_EPOCH','0')
MAP = yaml.safe_load((ROOT/'theory/calibration_map.yaml').read_text())
H1B = MAP['surplus']['h1b']['lambda_level1']
P2 = MAP['process']['p']['extension']
W0 = 20427/59531
W14 = 14660/38271
N = 65536
SEED = 248186
DESIGNS = ['No fee','Upfront','Top subsidy','Pooled financing','Payroll / hybrid','Employer at start','Delay refund']


def queue(eps,sd,delta):
    """Analytic normal integral of the reference supply_response."""
    m = -sd*ndtri(eps)
    def capped(x):
        return x*ndtr(-x/sd)-sd*norm.pdf(x/sd)
    return capped(m+delta)-capped(m)


def population(p,wages,n=N,seed=SEED):
    pop = ref.draw_population(p,n=n,seed=seed,W_share=W0,W_ell_shift=0)
    ix = np.minimum((ndtr(pop.q)*len(wages)).astype(int),len(wages)-1)
    wage = wages.monthly.to_numpy()[ix]*p.w/wages.monthly.median()
    pop.level = wages.level.to_numpy()[ix]
    pop.z = (wage-p.w0_ratio*p.w)/p.beta
    return pop


def surplus(p,pop,h,historic=False):
    par = replace(p,H=h)
    lam = H1B['unweighted_projection'] if historic else np.array(H1B['level_probabilities'])[pop.level-1]
    continuation = pop.z*ref.annuity(12*p.G_years,p.r_annual)*(1-(1-lam)**ref.n_seasons(h))
    return ref.S_bar(par,z=pop.z,Gam=continuation),continuation


def calibrate(p,pop,target):
    """Bridge from asinh awards to log realizations. Pre-fee take-up is normalized."""
    vals = []
    for h in (12,29,36):
        s,_ = surplus(p,pop,h,True)
        if h==12:
            initial = s
        vals.append(p.beta*np.maximum(initial+P2*(s-initial),0))
    def intercept(scale):
        return brentq(lambda c:np.mean(expit((vals[0]-c)/scale))-.5,vals[0].min()-45*scale,vals[0].max()+45*scale)
    def response(scale,inc,i):
        delta = np.log(np.mean(expit((vals[i]-inc)/scale))/.5)
        return np.log(W14*np.exp(queue(p.eps_M*p.eps_ratio,p.s_gap,delta))+(1-W14)*np.exp(queue(p.eps_M,p.s_gap,delta)))
    def objective(scale):
        return response(scale,intercept(scale),1)-target
    scale=brentq(objective,.01,1e5)
    inc=intercept(scale)
    fitted=response(scale,inc,1)
    return scale,inc,fitted,response(scale,inc,2)-fitted


def solve(p,pop,design,scale,inc,reference=None,risk=True):
    """Sequential recommendation decisions. Both offer states are integrated at entry."""
    s1,g1 = surplus(p,pop,12)
    s36,_ = surplus(p,pop,36)
    a = p.p*ref.Pi(p)
    first = replace(p,H=12)
    m1 = ref.months_worked(first)
    add = (s36-s1)/a
    w = pop.z*p.beta+p.w0_ratio*p.w
    no = design=='No fee'
    upfront = design in ('Upfront','Top subsidy','Delay refund')
    deferred = design in ('Payroll / hybrid','Employer at start','Employer escrow')
    pooled = design=='Pooled financing'
    r1 = 0 if no else p.F1*p.chi
    r2 = 0 if no else p.F2*(1-(1-P2)*p.rho)
    cash = ref.fee_cash(first,'Q' if design=='Delay refund' else 'U',r1) if upfront else 0.
    subsidy = np.where((design=='Top subsidy') & (pop.group==1),cash,0.)
    residual = cash-subsidy
    eff = residual*r1/cash if cash>0 else np.zeros_like(pop.q)
    mode = 'Q' if design=='Delay refund' else 'U'
    # Conditional expected monthly wage savings on an initial producing match.
    state = []
    for offer,prob in [(0,1-p.o),(1,p.o)]:
        # Initial advance first, renewal after a verified match. Firm advances first
        # up to the pledgeable share of the *12-month* option (conservative).
        advance = np.maximum(0,ref.theta(first,s1)*s1) if offer else 0.
        remaining = np.maximum(pop.ell-np.maximum(residual-advance,0),0)
        ext_cash = 0 if deferred or pooled or no else p.F2
        ext_offer = np.maximum(0,((1-p.varrho)*(1-p.beta)*P2*add+p.kappa)/(1-(1-P2)*p.rho))
        renew = (P2*add>=r2) & (remaining+p.savings*w*m1/a+ext_offer>=ext_cash)
        if pooled:
            # Pool covers both fee rounds and recovers them via the entry surcharge.
            renew = P2*add>=0
        gross = s1+a*renew*P2*add
        net = gross-a*renew*(0 if pooled else r2)
        person=replace(pop,Sbar=net,o=np.full_like(pop.o,offer))
        if deferred:
            part,price,timing=ref.participates(first,person,'D',r1)
            # A prefunded employer account requires an identified sponsor. Principal
            # is released to Treasury only on start, and returned otherwise.
            if design=='Employer escrow' and not offer and r1>0:
                timing=part.copy()
                part=np.zeros_like(part)
        elif no or pooled:
            part=net>=0
            price=~part
            timing=np.zeros_like(part)
        else:
            # Reference Q liquidity/price gates already use actuarial net fees.
            part,price,timing=ref.participates(first,person,mode,r1,b=subsidy)
        share = p.beta if offer or deferred else 1.
        if design=='Delay refund' and not offer:
            share=1.  # ex-ante payer bears the entire fee without a prior offer
        first_cost = (p.beta*r1 if deferred else share*eff)
        phi = np.where(part,p.beta*net-first_cost,0.)
        rev = r1+a*renew*r2
        paid_school = (rev if pooled else subsidy*p.chi)
        mean_worker = np.where(part,p.beta*gross-first_cost-(0 if pooled else p.beta*a*renew*r2),0.)
        worker_fee = np.where(part,p.beta*gross-mean_worker,0.)
        state.append(dict(prob=prob,part=part,price=price,timing=timing,phi=phi,gross=gross,renew=renew,
                          student=mean_worker,firm=part*((1-p.beta)*gross-rev+paid_school)+worker_fee,
                          school=part*paid_school,revenue=part*rev,months=part*(m1+24*a*renew*P2),
                          risk=np.zeros_like(gross)))
        if risk:
            # Conditional CARA risk premium using the exact reference state payoffs.
            # Quadrature only over the smooth d..D segment. Renewal is a Bernoulli
            # conditional on a producing match. Continuation lottery value is its mean.
            # Payroll ceiling is type-specific and cannot exceed available flow surplus.
            cap=np.minimum(np.maximum(pop.z,0),p.fbar_share*p.z)*m1
            payroll=np.minimum(r1,cap) if design=='Payroll / hybrid' else 0.
            employer=(r1-payroll)/a if deferred else 0.
            upfront_paid=share*residual
            u_d,u_D=ndtr((p.d-p.mu)/p.sigma),ref.Pi(p)
            nodes,weights=np.polynomial.legendre.leggauss(12)
            us=(u_d+u_D)/2+nodes*(u_D-u_d)/2
            times=[p.d,*(p.mu+p.sigma*ndtri(us))]
            weights=[u_d,*(weights*(u_D-u_d)/2)]
            def logterm(weight,value):
                return np.log(max(weight,1e-300))-p.gamma*value
            fail=-upfront_paid*(1-p.rho)
            late=0 if design=='Delay refund' else -upfront_paid
            logmgf=np.logaddexp(logterm(1-p.p,fail),logterm(p.p*(1-u_D),late))
            # Subsequent upfront fee refunds on non-issuance; deferred extension
            # charge collects on success only. No extra extension delay is modeled.
            ext_ok=p.beta*(add-(0 if pooled else (r2/P2 if deferred else (0 if no else p.F2))))
            ext_fail=0 if deferred or pooled or no else -p.beta*p.F2*(1-p.rho)
            ext_log=np.where(renew,np.logaddexp(logterm(P2,ext_ok),logterm(1-P2,ext_fail)),0.)
            for tau,weight in zip(times,weights):
                worked=12-max(tau,p.d)
                s_tau=pop.z*worked+g1-p.K
                refund=(tau-p.d)/(12-p.d) if design=='Delay refund' else 0.
                charge=upfront_paid*(1-refund)+p.beta*(payroll*worked/m1+employer)
                logmgf=np.logaddexp(logmgf,logterm(p.p*weight,p.beta*s_tau-charge)+ext_log)
            rp=mean_worker+logmgf/p.gamma
            assert np.min(rp[part],initial=0)>-.02, (design,float(np.min(rp[part])))
            state[-1]['risk']=part*np.maximum(rp,0)
    mix=lambda key:sum(st['prob']*st[key] for st in state)
    phi = mix('phi')
    surcharge=np.zeros_like(phi)
    if pooled:
        for group in (0,1):
            ix=pop.group==group
            def balance(t):
                e=expit((phi[ix]-t-inc)/scale)
                return t-np.average(mix('school')[ix],weights=e)
            surcharge[ix]=brentq(balance,0,p.F1+p.F2+1)
    enroll=expit((phi-surcharge-inc)/scale)
    ref_e=enroll if reference is None else reference
    weights=np.zeros_like(phi)
    groups=[]
    for group,base in [(0,1-W0),(1,W0)]:
        ix=pop.group==group
        shift=np.log(enroll[ix].mean()/ref_e[ix].mean())
        response=queue(p.eps_M*(p.eps_ratio if group else 1),p.s_gap,shift)
        mass=base*np.exp(response)
        groups.append((shift,mass))
        weights[ix]=mass*enroll[ix]/enroll[ix].sum()
    total=weights.sum()
    score=lambda x: float(weights@np.broadcast_to(x,weights.shape))
    part=mix('part')
    match=score(part)
    receipt=score(mix('revenue'))
    tuition=p.m_u*total
    school=tuition+score(surcharge-mix('school'))
    employer=score(mix('firm'));student=score(mix('student')-surcharge)
    gross=score(sum(st['prob']*st['part']*st['gross'] for st in state))
    rp=score(mix('risk'))
    assert np.isclose(student+employer+school-tuition+receipt,gross,atol=1e-7)
    if pooled: assert abs(school-tuition)<1e-7
    if design=='Top subsidy': assert score(mix('school'))<=W0*p.F1+1e-7
    price=score(mix('price'));timing=score(mix('timing'))
    assert abs(match+price+timing-total)<1e-8
    extension=score(sum(st['prob']*st['part']*st['renew']*a for st in state))
    extern=score(mix('months')*p.zeta_share*p.w)
    out=dict(enrollment=total,top_share=groups[1][1]/total,dln_demand_M=groups[0][0],dln_demand_W=groups[1][0],
             enroll_M=groups[0][1],enroll_W=groups[1][1],recommendations=match,renewals=extension,price=price,timing=timing,
             timing_surplus=score(sum(st['prob']*st['timing']*st['gross'] for st in state)),
             q=score(part*pop.q)/match,liquidity=score(part*pop.ell)/match,student=student,firm=employer,school=school,
             tuition=tuition,receipts=receipt,risk=rp,global_ce=gross-rp,us=employer+school+receipt+extern,externality=extern,
             surcharge=score(surcharge)/total,school_paid=score(mix('school')),payroll_ceiling=p.fbar_share*p.z*m1)
    return out,enroll


def early_target():
    """Historical MA entry estimates using only 2004–14 outcomes and sample support."""
    from icpsr_inputs import V1,CHECK
    fields=pd.read_parquet(CHECK/'classification.parquet')[['cip','cohort']]
    awards=pd.read_stata(V1/'ipeds_cip_panel_ready.dta',columns=['year','CIPCODE','AWLEVEL','asin_nra_t'],convert_categoricals=False)
    d=awards[awards.year.between(2004,2014) & awards.AWLEVEL.eq(7)].merge(fields,left_on='CIPCODE',right_on='cip',validate='m:1')
    wide=d.pivot(index=['cip','cohort'],columns='year',values='asin_nra_t').dropna()
    group=wide.index.get_level_values('cohort').to_numpy()
    control=(group==0)|(group>2014)
    pieces=[]
    for c in (2008,2011,2012):
        treated=group==c
        for yr in range(c,min(c+6,2014)+1):
            change=(wide[yr]-wide[c-1]).to_numpy(float)
            mt,mc=change[treated].mean(),change[control].mean()
            influence=np.zeros(len(wide))
            influence[treated]=(change[treated]-mt)/treated.sum()
            influence[control]=-(change[control]-mc)/control.sum()
            pieces.append((treated,mt-mc,influence))
    count=sum(t.sum() for t,_,_ in pieces)
    att=sum(t.sum()*b for t,b,_ in pieces)/count
    inf=sum(t.sum()*i+t*(b-att) for t,b,i in pieces)/count
    return att,float(np.linalg.norm(inf)),len(wide)


def supplementary(p,pop,wages,regime,scale,inc,out,base_e,early):
    rows=[]
    # Comparisons of dispersion use one common no-fee baseline and fixed tastes.
    for sg in (.75,1.5,2.5):
        par=replace(p,sigma=sg)
        st,_=solve(par,pop,'Upfront',scale,inc,base_e)
        rows.append([regime,sg,st['enrollment'],st['student']-st['risk'],st['firm'],st['school'],st['receipts'],st['global_ce'],st['us']])
    pre=replace(p,eps_ratio=1.)  # avoid using the 2014–19 shift in the cutoff fit
    _,_,fitted,hold=calibrate(pre,pop,early[0])
    strict=[regime,early[0],early[1],early[2],fitted,hold,-.038<=hold<=.156]
    matched=[]
    target=out['receipts']
    for design in ['Pooled financing','Payroll / hybrid','Employer at start','Delay refund']:
        def outcome(mult,risk=False):
            par=replace(p,F1=mult*p.F1,F2=mult*p.F2)
            return solve(par,pop,design,scale,inc,base_e,risk=risk)[0]
        def gap(mult):return outcome(mult)['receipts']-target
        # Follow the increasing branch from zero. Discrete empirical liquidity
        # thresholds can leave a small residual; report it rather than round it away.
        lo=0.; root=None
        for hi in [.25,.50,.75,1,1.10,1.25,1.5,2,3]:
            if gap(hi)>=0:
                root=brentq(gap,lo,hi,xtol=1e-7)
                break
            lo=hi
        if root is None:
            matched.append([regime,design,'no bracket',np.nan,target,np.nan,np.nan,np.nan,np.nan])
        else:
            st=outcome(root,True)
            matched.append([regime,design,'root',root,target,st['receipts']-target,st['enrollment'],st['global_ce']-out['global_ce'],st['us']-out['us']])
    alt=population(p,wages,n=32768,seed=2026)
    _,e=solve(p,alt,'No fee',scale,inc,risk=False)
    rep,_=solve(p,alt,'Upfront',scale,inc,e,risk=False)
    return rows,strict,matched,abs(out['enrollment']-rep['enrollment'])


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--refresh-inputs',action='store_true')
    args=ap.parse_args()
    if args.refresh_inputs or not (RAW/'wage_draws.parquet').exists():
        public_inputs()
    inputs=json.loads((RAW/'moments.json').read_text())
    wages=pd.read_parquet(RAW/'wage_draws.parquet')
    assert np.allclose(inputs['wages'],[ref.load_params(regime=r).w for r in REGIMES])
    assert abs(inputs['net']-ref.load_params().m_u)<1e-8
    fits=[]; totals=[]; sweeps=[]; extrap=[]; checks=[]
    unc=[]; strict=[]; matched=[]; params=[]; mechanisms=[]; transport=[]; external=[]
    early=early_target()
    for r in REGIMES:
        p=ref.load_params(regime=r);pop=population(p,wages)
        for label,target in [('MA',.1913),('Total degrees',.1667)]:
            scale,inc,fit,held=calibrate(p,pop,target)
            fits.append([r,label,target,scale,inc,fit,held,held-.0592,-.038<=held<=.156])
            assert abs(fit-target)<1e-8
            if label=='MA': primary=(scale,inc)
        scale,inc=primary
        zero,base_e=solve(p,pop,'No fee',scale,inc)
        for name in DESIGNS:
            out,_=solve(p,pop,name,scale,inc,base_e)
            totals.append(dict(regime=r,design=name,**out))
        # Duration-only score: derivative of group log demand with common, small
        # change in Nash-shared money, followed by the same nonlinear supply map.
        cost=p.beta*(p.F1*p.chi+p.p*ref.Pi(p)*p.F2*(1-(1-P2)*p.rho))
        shifts=[]
        for group in (0,1):
            e=base_e[pop.group==group]
            shifts.append(-cost*(e*(1-e)).mean()/(scale*e.mean()))
        naive=(1-W0)*np.exp(queue(p.eps_M,p.s_gap,shifts[0]))+W0*np.exp(queue(p.eps_ratio*p.eps_M,p.s_gap,shifts[1]))
        up=totals[-len(DESIGNS)+1]
        historic29=surplus(p,pop,29,True)[0];historic36=surplus(p,pop,36,True)[0]
        equiv=float((P2*(historic36-historic29)).mean()/p.chi)
        extrap.append([r,100*(naive-1),100*(up['enrollment']-1),equiv,cost,up['top_share'],up['top_share']>=W14])
        # Nested experiments telescope. Ordering is part of the estimand.
        rich=replace(pop,ell=np.full_like(pop.ell,1e7))
        value,_=solve(replace(p,o=1.,varrho=0.,kappa=1e5),rich,'Upfront',scale,inc,base_e)
        hold,_=solve(p,rich,'Upfront',scale,inc,base_e)
        for step,left,right in [('fee value',zero,value),('offer timing and hold-up',value,hold),('cash constraints',hold,up)]:
            mechanisms.append([r,step,100*(right['enrollment']-left['enrollment']),
                               right['student']-right['risk']-left['student']+left['risk'],
                               right['firm']-left['firm'],right['school']-left['school'],
                               right['global_ce']-left['global_ce'],right['us']-left['us']])
        for years,shift in [(0.,0.),(3.,0.),(6.,0.),(6.,.5)]:
            par=replace(p,G_years=years)
            alt=replace(pop,ell=pop.ell*np.exp(shift*pop.group))
            sc,it,_,pred=calibrate(par,alt,.1913)
            reference,e=solve(par,alt,'No fee',sc,it)
            scenario,_=solve(par,alt,'Upfront',sc,it,e)
            transport.append([r,years,shift,pred,scenario['enrollment'],scenario['top_share'],
                              scenario['global_ce']-reference['global_ce'],scenario['us']-reference['us']])
        for moment,observed,se in [('2008 entry',.1006,.0669),('2011 entry',.3227,.0895),('2012 entry',.3115,.1417)]:
            external.append([r,moment,observed,se,.1913,(.1913-observed)/se])
        rows,cut,budget,mc=supplementary(p,pop,wages,r,scale,inc,up,base_e,early)
        unc.extend(rows);strict.append(cut);matched.extend(budget)
        checks.append([r,'independent 32768-draw enrollment difference',mc])
        for key in ['F1','F2','w','p','mu','sigma','d','D_minus_d','w0_ratio','varrho','kappa','beta','o','ell_median','ell_sdlog','corr_qL','savings','RRA','zeta_share','fbar_share','m_u','eps_M','eps_ratio']:
            params.append([r,key,getattr(p,key)])
        for attr,values in [('sigma',MAP['process']['sigma_tau']['grid']),('o',[.2,.4,.6]),('ell_median',[10,25,60]),('kappa',[0,5,10])]:
            for value in values:
                par=replace(p,**{attr:value});sample=population(par,wages)
                # Preference calibration frozen: changing uncertainty tests the same economy.
                z,ref_e=solve(par,sample,'No fee',scale,inc,risk=False)
                full,_=solve(par,sample,'Upfront',scale,inc,ref_e,risk=False)
                sweeps.append([r,attr,value,full['enrollment'],full['timing'],full['top_share'],full['student']-z['student'],full['firm']-z['firm'],full['school']-z['school']])
        ref_test=ref.supply_response(p.eps_M,p.s_gap,-.28)
        checks.append([r,'analytic vs reference queue',abs(queue(p.eps_M,p.s_gap,-.28)-ref_test)])
    domestic=[]
    observed=pd.read_parquet(AUD/'data/benchmark/ma_cells.parquet')
    obs=observed[(observed.year==2019)&(observed.cohort==2008)]
    nr_dom=obs.nr.sum()/obs.other.sum()
    for row in totals:
        if row['design']!='Upfront':
            continue
        p=ref.load_params(regime=row['regime'])
        displaced=0.
        for weight,eps,shift in [(W0,p.eps_M*p.eps_ratio,row['dln_demand_W']),(1-W0,p.eps_M,row['dln_demand_M'])]:
            # Attribute losses proportionately to the binding and slack components
            # of the reference queue's exact log-response under contraction.
            response=queue(eps,p.s_gap,shift)
            binding=response-eps*shift
            displaced+=weight*(1-np.exp(response))*binding/response
        loss=1-row['enrollment']
        for close in [0,18128/37363]:
            for crowd in [0,.25,.5]:
                change=nr_dom*((1-close)*crowd*displaced-close*loss*20761/18128)
                domestic.append([row['regime'],close,crowd,nr_dom,100*change])
    table('production_domestic',pd.DataFrame(domestic,columns=['regime','assumed closure share','replacement rate','2019 NR / other','other awards % change']),'Conditional accounting. Refillable initially rationed losses yield replacement opportunities. The closure stress applies the historical gross new-cell share and other/nonresident growth ratio in reverse. Fixed 2019 award mix. Neither closures nor replacement rates are observed after the proposed fee. The historical domestic ATT estimates a different policy and outcome.')
    margin=[]
    for row in totals:
        if row['design']!='Upfront':
            continue
        for label,mu in [('all-student net',inputs['net']),('graduate sticker proxy',inputs['sticker'])]:
            margin.append([row['regime'],label,mu,mu*(row['enrollment']-1)])
    table('production_margin',pd.DataFrame(margin,columns=['regime','tuition proxy','two-year margin','school change']),'School operating exposure under full pass-through, in 2024 $k per no-fee enrollee; program-specific marginal costs and aid are unobserved.')
    table('production_mechanisms',pd.DataFrame(mechanisms,columns=['regime','incremental mechanism','enrollment pp','student CE','firm','school','global CE','US']),'Nested accounting per no-fee student. First charge fees with all offers precommitted and ample liquidity; next restore offer timing and limited commitment with ample cash; finally restore the liquidity distribution. Contributions telescope; order and simultaneous bargaining effects matter.')
    table('production_transport',pd.DataFrame(transport,columns=['regime','H-1B continuation years','W log-liquidity premium','2016 prediction','enrollment','top share','global CE change','US change']),'Recalibrate historical entry fit for each continuation assumption. Zero removes the continuation payoff; 0.5 raises top-group median liquidity by exp(0.5). Six years and zero wealth sorting give the reported specification.')
    table('production_untargeted',pd.DataFrame(external,columns=['regime','cohort','observed','SE','common model response','difference / SE']),'Separate MA cohort checks. One common duration response omits cohort-specific institutions and labor markets. Standardized differences are descriptive and ignore sampling error in the fitted target.')
    table('production_parameters',pd.DataFrame(params,columns=['regime','parameter','value']).pivot(index='parameter',columns='regime',values='value').reset_index(),'Reference Params notation; dollar values in thousands of 2024 dollars. The calibration map distinguishes observed proxies, behavioral assumptions and calibrated moments. F1/F2 are real equivalents of nominal $70k/$30k.')
    table('production_cutoff',pd.DataFrame(strict,columns=['regime','2004–14 target','field SE','balanced MA fields','fit','2016 prediction','in CI']),'2004–14 only. Historical MA cohorts vs fields untreated through 2014. Field balance uses only these eleven years. No 2015 or later outcome sets the target or the relative queue parameter (set to one). Other transported inputs are known today; this is a retrospective outcome holdout.')
    un=pd.DataFrame(unc,columns=['regime','sigma','enrollment','student CE','firm','school','receipts','global CE','US'])
    for col in un.columns[2:]:
        un[col]=un[col]-un.groupby('regime')[col].transform('first')
    table('production_uncertainty',un,'Changes under the proposed fees relative to sigma=0.75 in the same regime, holding the mean, deadlines, tastes, resources and original no-fee normalization fixed. Enrollment per original entrant; monetary changes in 2024 $k. School payoff uses the common net accounting margin.')
    table('production_budget_match',pd.DataFrame(matched,columns=['regime','design','status','fee multiplier','target revenue','residual','enrollment','global CE gain','US gain']),'Aggregate receipts per original entrant matched to the proposed upfront design, allowing both fee rates to scale proportionately. Gains compare with the upfront policy. No bracket means target not reached at evaluated rates through three times the nominal schedule; this does not prove global infeasibility.')
    emit(fits,totals,sweeps,extrap,checks)


def emit(fits,totals,sweeps,extrap,checks):
    fits=pd.DataFrame(fits,columns=['Regime','Calibration','Target','Logit scale','Intercept','Fitted','2016 held out','Difference','In CI'])
    table('production_fit',fits,'No 2016 duration coefficient enters the fit. H=12 demand normalized to 0.50; historical supply group weights 2014. Prediction is a change in log modeled awards; measured outcome is a field-level change in asinh completions. CI membership is a descriptive check.')
    df=pd.DataFrame(totals).set_index(['regime','design'])
    def delta(col):
        return df[col]-df[col].groupby(level=0).transform('first')
    enrollment=df[['enrollment','enroll_M','enroll_W','top_share','recommendations','renewals','price','timing','q','liquidity']].copy()
    table('production_enrollment',enrollment.reset_index(),'Mass per no-fee enrollee; W=2012–14 top capacity quartile, M=rest. Share, mean productivity rank (normal score), and mean residual liquidity ($k) are conditional. Price + timing exclusions + initial recommendations = current enrollment. Renewals conditional on reaching employment.')
    welfare=pd.DataFrame({c:delta(c) for c in ['student','risk','firm','school','receipts','externality','global_ce','us']})
    table('production_welfare',welfare.reset_index(),'Changes from no fee, thousands of 2024 dollars per no-fee entrant. Student = expected match payoff after financing; subtract risk premium for CE. School includes tuition-margin proxy and net contributions. Global CE = match surplus less student risk premium. US = firms + schools + Treasury + externality. Outside schooling utility is unmeasured.')
    cash=df[['receipts','school_paid','surcharge','payroll_ceiling','timing_surplus']].reset_index()
    table('production_financing',cash,'Public receipts and school advances per original enrollee; surcharge per current enrollee. Payroll ceiling = reference-type first-period capacity under 12 months; production applies individual caps and collects the residual at the job start. Timing surplus is foregone gross match surplus in the timing-excluded set, before risk.')
    ex=pd.DataFrame(extrap,columns=['Regime','Naive enrollment %','Full enrollment %','Duration-equivalent fee ($k)','Nash value cost ($k)','Top share','Restores 2014 share'])
    table('production_extrapolation',ex,'Same supply response under both scores. Naive uses the local no-fee derivative times the expected Nash share of the two fees, disregarding liquidity and hold-up. Duration-equivalent initial fee is E[ΔS(29→36)] / expected nonrefunded share, in 2024 $k. Restoration threshold = 14660/38271.')
    ss=pd.DataFrame(sweeps,columns=['regime','varied','value','enrollment','timing','top share','student Δ','firm Δ','school Δ'])
    table('production_sensitivity',ss,'One-at-a-time changes with logit tastes held fixed within regime; each policy is compared with its own no-fee economy. Party changes in expected dollars ($k), without risk adjustment.')
    table('production_validation',pd.DataFrame(checks,columns=['regime','test','absolute error']),'Each scenario also asserts the real-resource accounting identity, exhaustive participation decomposition and balanced pooling.')
    for _,name,err in checks: assert err < (.007 if name.startswith('independent') else 1e-5)
    plot(df,ex)
    (RAW/'production.json').write_text(json.dumps({'results':totals,'fit':fits.to_dict('records'),'extrapolation':ex.to_dict('records')},indent=2))


def plot(df,ex):
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
    colors=['#28667a','#b35038','#5f7344']
    fig,ax=plt.subplots(figsize=(6.8,3.5),layout='constrained')
    x=np.arange(3)
    for i,col in enumerate(['Naive enrollment %','Full enrollment %']):
        ax.bar(x+(i-.5)*.34,ex[col],width=.34,color=colors[i],label=['Duration-only extrapolation','Liquidity and hold-up'][i])
    ax.axhline(0,color='#333',lw=.7);ax.set_xticks(x,['Low','Baseline','High']);ax.set(xlabel='Friction regime',ylabel='Enrollment change (%)')
    ax.legend(frameon=False);fig.savefig(FIG/'production_fee_comparison.pdf')
    fig.savefig(FIG/'production_fee_comparison.png',dpi=190);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.6,4.4),layout='constrained')
    names=DESIGNS[1:]; yy=np.arange(len(names))
    for j,r in enumerate(REGIMES):
        ax.scatter(100*df.loc[r].loc[names].top_share,yy+.16*(j-1),color=colors[j],label=r.replace('_',' ').capitalize())
    ax.axvline(100*W0,color='0.4',linestyle=':',label='2019 share');ax.axvline(100*W14,color='0.35',linestyle='--',label='2014 share')
    ax.set_yticks(yy,names);ax.invert_yaxis();ax.set_xlabel('Share at top-quartile institutions (%)')
    ax.legend(frameon=False,ncols=2,loc='upper center',bbox_to_anchor=(.5,-.16))
    fig.savefig(FIG/'production_institution_shares.pdf')
    fig.savefig(FIG/'production_institution_shares.png',dpi=190);plt.close(fig)


if __name__=='__main__':
    main()
