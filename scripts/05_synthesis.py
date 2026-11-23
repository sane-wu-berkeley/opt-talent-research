"""Validate final outputs, draw event studies and assemble the empirical report."""
from pathlib import Path
import re
import duckdb
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from common import *

def read(name):return pd.read_parquet(DATA/(name+'.parquet'))
def md(name):
    return (TAB/(name+'.md')).read_text().split('\n\n',2)[-1].strip()
db=duckdb.connect()
def profile(file,keys):
    src=str(DATA/(file+'.parquet')).replace("'","''")
    n,distinct,lo,hi,yrs=db.sql(f"select count(*),count(distinct ({keys})),min(year),max(year),count(distinct year) from '{src}'").fetchall()[0]
    assert n==distinct
    return n,lo,hi,yrs
national=profile('national_degree_panel','cip,level,year')
school=profile('institution_degree_panel','UNITID,cip,level,year')
# Cross-check the two physically independent output panels on their common years.
db.read_parquet(str(DATA/'national_degree_panel.parquet')).create_view('nat')
db.read_parquet(str(DATA/'institution_degree_panel.parquet')).create_view('inst')
miss=db.sql("""with s as (select cip,level,year,sum(nr) nr,sum(total) total from inst group by all),
 n as (select * from nat where year>=2010 and total_first is not null)
 select count(*) from n full join s using(cip,level,year) where n.total_first is distinct from s.total or n.nr_first is distinct from s.nr""").fetchall()[0][0]
assert miss==0,miss
unique_schools=db.sql('select count(distinct UNITID) from inst').fetchall()[0][0]
cov=db.sql('select count(distinct year),count(distinct cip) from nat').fetchall()[0]
table('final_validation',pd.DataFrame([
    ['national unique keys',f'{national[0]:,}'],['institution unique keys',f'{school[0]:,}'],
    ['institution UNITIDs',f'{unique_schools:,}'],['national years',str(cov[0])],
    ['national distinct raw CIP strings',f'{cov[1]:,}'],
    ['discrepant first-major field / degree / year cells across finished panels',str(miss)]],
    columns=['check','verified value']),'Unique-key and independent panel-total checks against completed local Parquet files.')
a=read('national_results');mc=read('ppml_results');h=read('finance_results')
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'savefig.facecolor':'white'})
def save(fig,name):
    fig.savefig(FIG/(name+'.pdf'),bbox_inches='tight',metadata={'CreationDate':None,'ModDate':None})
    fig.savefig(FIG/(name+'.png'),dpi=175,bbox_inches='tight');plt.close(fig)
fig,axes=plt.subplots(2,2,figsize=(9,6.5),layout='constrained',sharex=True,sharey=True)
for ev,ax in zip([2008,2011,2012,2016],axes.flat):
    q=a[(a.event==ev)&(a.majors=='both')&(a.outcome=='nr')&(a.comparator=='never')&(a.period!='post')]
    for lev,label,color,off in [(5,"Bachelor’s","#176B82",-.12),(7,"Master’s","#B54A21",0),(9,"Doctorate (pooled)","#565083",.12)]:
        b=q[q.level==lev].copy();b['k']=b.period.astype(int)-ev
        b=pd.concat([b,pd.DataFrame([dict(k=-1,estimate=0,lower=0,upper=0)])]).sort_values('k')
        ax.errorbar(b.k+off,b.estimate,yerr=[b.estimate-b.lower,b.upper-b.estimate],fmt='o-',lw=.9,ms=3,color=color,label=label,alpha=.93)
    ax.axhline(0,lw=.7,color='#555');ax.axvline(-.5,lw=.8,ls='--',color='#888')
    ax.set_title(str(ev)+(' duration change' if ev==2016 else ' first eligibility'),loc='left')
    ax.set_xticks([-4,-2,0,2,4,6])
axes[0,0].legend(fontsize=7,loc='upper left',frameon=False)
fig.supxlabel('Years from reform');fig.supylabel('Difference in asinh nonresident awards')
save(fig,'national_event_studies')
fig,ax=plt.subplots(figsize=(7.4,3.7),layout='constrained')
yr=mc.Coefficient.str[-4:].astype(int)
ax.errorbar(yr,mc.Estimate,yerr=[mc.Estimate-mc['2.5%'],mc['97.5%']-mc.Estimate],fmt='o',capsize=3,color='#176B82',label='Estimate and 95% interval')
ax.scatter(2014,0,facecolors='white',edgecolors='#176B82',label='Reference year',zorder=3)
ax.axvline(2015.5,ls='--',color='#999',lw=1);ax.axhline(0,color='#555',lw=.8)
ax.set_xticks(range(2012,2020));ax.set_ylabel('Log relative nonresident award rate')
ax.set_title('Master’s completions diverged before the 2016 rule',loc='left',weight='bold')
ax.legend(frameon=False,fontsize=8,loc='upper left')
save(fig,'masters_count_event_study')
key=a.query("majors=='both' and level==7 and outcome=='nr' and comparator=='never' and period=='post'")[['event','design','n_t','n_c','estimate','se','lower','upper']]
table('masters_benchmark_summary',key,'Equal-weight field changes. Outcome is asinh nonresident awards. Intervals account for field-level variation.')
fx=h.query("window=='post' and outcome=='anr'")[['dimension','estimate','se_two_way','lower','upper','schools']]
table('financial_summary',fx,'Relative change in asinh nonresident awards per within-sector SD. Each specification uses its own complete-case sample.')

report=f"""# STEM OPT and the distribution of U.S. degree completions

**Independent empirical reconstruction | Sane Wu, UC Berkeley | November 22, 2026**

## Publication decision

**No-go for a causal paper attributing the post-2016 increase in nonresident master’s awards to the STEM OPT rule. Go for a descriptive paper on which fields and institutions accounted for the increase.** The 2016 list introduced no newly eligible six-digit field in the contemporary CIP 2010 dictionary. The 2016 rule lengthened the extension for previously eligible degrees and changed training and employer requirements. Relative master’s awards rose a year before the rule even after conditioning on field-wide demand and university-wide recruitment. The financial estimates do not identify a university budget mechanism. [DHS final rule](https://www.govinfo.gov/content/pkg/FR-2016-03-11/pdf/2016-04828.pdf)

## Data, sample and reconciliation

The national panel contains **{national[0]:,} unique field × degree × year observations, {national[1]}–{national[2]}**. The first-major institution panel contains **{school[0]:,} unique UNITID × field × degree × year observations, {school[1]}–{school[2]}**. We keep observed school–program cells and reported zeros. NCES administrative imputations remain as published, with source status flags where provided. IPEDS reports awards. One person can earn multiple awards, and nonresident status covers a wider population than F-1 students. The analysis calls the residual group “other recipients.” Complete annual coverage through 2024 supports descriptive work. Event-study windows end by 2019 to avoid conflating the reform with the pandemic, later list expansions and the switch to CIP 2020. [Final panel validation](tables/final_validation.md) · [Annual archive inventory](tables/source_members.md) · [IPEDS release documentation](https://nces.ed.gov/Ipeds/help/complete-data-files)

The local archives contain revised completions for 2004–2023 and a provisional 2024 member. The detailed rows reconcile to school-reported totals for both nonresident and total awards in every paired school × degree × major-order cell. In the original-release 2008–2013 files, seven-character, space-padded “99” labels could enter a naïve six-digit field filter. The selected revised releases have this anomaly in 2008–2012. The annual diagnostic measures the exact number of affected rows and master’s awards. Neither series of aggregate labels survives a 20-year field balance requirement. [Panel coverage](tables/panel_coverage.md) · [Reconciliation by year and measure](tables/reconciliation.md)

The supplied Stata program keeps both major orders, collapses professional and research doctorates together, and requires 20 observed years from 2004 through 2023 before event trimming. We retain both a first-major series and a combined series, and a research/scholarship doctorate subset wherever award code 17 exists. Awards in this subset can include research doctorates other than the PhD. Its introduction prevents a pure research-doctorate contrast for 2008. The local detailed CSV rows contain award levels 3, 5, 7 and harmonized 9. The authors’ additional 12 and 15 categories have no observed detailed rows in these extracts. The subsequent ICPSR audit verified the source-level definition of code 12 against every deposited field-year. [Program audit](replication_program_audit.md) · [Twenty-year sample counts](tables/benchmark_balance.md)

The list reconstruction uses explicit 2008, 2011 and 2012 designations and the four core series plus specific related fields in 2016. We crosswalk explicit one-to-one moves. We leave open-ended deletions, births, unsupported labels and reversals out of comparisons when historical treatment cannot be assigned. Recoding a continuing subject can still change how the institution uses a code. The “never” group is defined relative to the four historical lists through 2016. The source-record appendix lists the unresolved labels that remain in the totals checks. [Historical list and taxonomy audit](eligibility_crosswalk_audit.md) · [Unmapped source labels](tables/unmapped_codes.md)

## National benchmark

For each entry cohort, degree and event year, we subtract the prior-year baseline from each field’s asinh award count, then subtract the comparison fields’ mean change. Each field receives equal weight. We compare fields observed in every year of the specified window. The main comparator consists of never-listed fields. For 2011 and 2012 we also report contrasts against the 2008 cohort, which had already gained eligibility. These measure differential growth against an exposed group. The pooled post column averages the available event-year through year +6 changes, capped at 2019. The 2016 duration model compares fields listed since 2008 with never-listed fields. It covers 2016–2019. Estimates across reforms have different horizons. Standard errors use variation across entire field trajectories. Lead tests use their full covariance. An asinh coefficient has no uniform percentage interpretation, particularly near zero. [Cohort support](tables/cohort_support.md) · [All outcomes and degrees](tables/national_did.md) · [Joint lead tests](tables/national_leads.md)

{md('masters_benchmark_summary')}

The 2011 and 2012 estimates are positive for nonresident master’s awards. Their post windows extend into the 2016 package. Attributing the entire subsequent change to original entry requires ruling out that differential exposure and other field-specific demand shocks. The national 2016 master’s contrast has a wide interval around a modest positive point estimate. The independent 20-year benchmark replaces never-only comparisons with not-yet-listed fields where both observations survive the Stata program’s event trim. For master’s awards, its 2008, 2011 and 2012 estimates with both majors are 0.100, 0.362 and 0.291. With first majors only they are 0.096, 0.372 and 0.298. Field harmonization raises the number of master’s fields observed in all 20 years from 742 raw codes to 793 lineages. Applying the April 2008 family language literally flags 43 more CIP 2000 codes than the archived September list. Dropping all disputed lineages reduces the 2012 master’s treated sample from 56 to 26 fields. The estimate changes from 0.312 (SE 0.142) to 0.483 (SE 0.242). The 2016 master’s point estimate stays near 0.059. This ambiguity matters more for identifying entry in 2012 than duration in 2016. The subsequent [ICPSR V1 replication check](icpsr_v1_replication.md) verifies the author workbooks, count outcomes and saved treatment assignments. The native Stata run remains outstanding. [Policy-definition sensitivity](tables/list_definition_sensitivity.md) [Balanced benchmark and standard errors](tables/balanced_not_yet_did.md) · [Published study](https://www.aeaweb.org/articles?id=10.1257/pandp.20261100) · [Author deposit](https://www.openicpsr.org/openicpsr/project/248186/version/V1/view)

![National cohort event studies](figures/national_event_studies.png)

*Figure 1.* Equal-weight national field contrasts with pointwise 95% intervals. Zero at year −1 is the reference. The 2016 panel compares previously eligible fields with never-listed fields. [Vector figure](figures/national_event_studies.pdf) · [Event table](tables/national_events.md)

## The 2015 increase and identification

From 2014 to 2015 the aggregate log ratio of nonresident to other master’s awards in eligible fields relative to comparison fields rose **0.207**. It rose **0.196** from 2015 to 2016. Computer science (11.0701), electrical and electronics engineering (14.1001), and computer and information sciences, general (11.0101) contributed 6,166 of the 12,604 additional eligible-field nonresident awards in the first interval. Continuing institution–program cells account for 11,507 of that year’s gain. A mid-2016 rule cannot by itself explain a departure already visible in 2015. Anticipation of legal or policy change, international recruitment and sector-specific labor demand remain competing explanations. The IPEDS reporting year ends in June, so the 2016 awards year includes only a short period under the May rule. [Annual odds](tables/aggregate_jump.md) · [Field contributions](tables/fields_2015.md) · [Cell decomposition](tables/cell_accounting.md)

The annual Poisson pseudo-maximum likelihood model compares nonresident and other awards within master’s programs. It includes school × field × residency-group, school × year × residency-group, and field × year fixed effects. Year-specific coefficients capture relative changes for nonresidents in eligible fields. The comparison omits the 2011 and 2012 cohorts. The 2015 coefficient relative to 2014 is **0.161 log points** (SE 0.031). In 2016 it is **0.338** (SE 0.054). The joint test of all three pre-reform coefficients rejects equality to zero. CIP-clustered intervals are pointwise and may be optimistic under shocks shared across related CIPs. Of 552,720 group observations, fixed-effect singleton and separation checks remove 122,852. The retained sample emphasizes programs with informative within-cell variation. [Count model estimates](tables/count_event_study.md) · [Fit and joint-test diagnostics](tables/count_fit_diagnostics.md)

![Master’s event study](figures/masters_count_event_study.png)

*Figure 2.* Relative log award rates with 95% CIP-clustered intervals. Open point marks the 2014 reference. The vertical line separates the 2015 and 2016 annual observations. [Vector figure](figures/masters_count_event_study.pdf)

A sensitivity calculation subtracts an assumed continuation of the observed 2014–2015 differential growth from the average 2017–2019 contrast. The unadjusted contrast is 0.400 (SE 0.059). At half the 2015 drift, it is 0.078 (SE 0.050). At three quarters, it changes sign to −0.084 (SE 0.070). These scenarios expose the identifying assumption. They do not estimate which trend would actually have prevailed. [Trend sensitivity](tables/trend_sensitivity.md)

A separate paired-cell model gives each continuing school–program cell equal weight and differences the asinh nonresident and other outcomes. It compares the 2012–2014 average with 2017–2019. In the clean comparison, the unadjusted estimate is −0.037 (two-way SE 0.043). With school and two-digit field effects in changes it is −0.232 (SE 0.088), and −0.230 with the baseline nonresident-exposure interaction. Field effects place more identifying weight on families containing both eligible and comparison programs. A coefficient on this scale can differ in sign from a model of relative award rates that includes larger and noncontinuous programs. The discrepancy, plus the 2015 lead in the count model, weakens a single causal interpretation. [Comparison groups, 2015 jump and fixed-effect sensitivities](tables/school_sensitivities.md)

## Reclassification and institutional finance

We screen within schools and two- and four-digit families for simultaneous gains of at least five eligible-field nonresident awards and losses of at least five comparison-field awards. In 2016, 19 of 865 comparable two-digit school–families pass the screen. None has unchanged total family awards. The four-digit screen flags 2 of 149, again with no exact total offset. In 2017 the broader screen flags 37 of 938, with one exactly flat total. Small transfers, offsetting independent admissions changes, and wholly disappearing categories escape or confound this test. From 2014 to 2019 eligible-field nonresident awards rose by 37,363. Continuing cells contributed 20,213, cells observed only at the endpoint contributed 18,128, and cells observed only at baseline accounted for 978. This documents both continuing-program growth and changing reporting coverage. Administrative proof of strategic recoding would require program histories or registrar records. [Recoding screens by year and cohort](tables/recoding_screen.md) · [Endpoint accounting](tables/cell_accounting.md)

For each institution we use pre-reform endowment relative to annual expenses, tuition revenue relative to total revenue, and the fraction of awards in previously eligible STEM fields. Financial measures require complete baseline years, stable accounting form and control, and separate reporting. We standardize by form and sector before estimating interactions. Schools with missing endowments remain missing. The panel preserves directory control, vintage-specific Carnegie basic class, instructional spending and core revenue/expense measures. Core amounts subtract reported auxiliary, hospital and, where applicable, independent operations components from totals. Missing component values can limit coverage. GASB current assets include noncash items. Unrestricted liquid assets have no comparable cross-sector series here. The 2024 finance endpoints returned 404, so the 2024 panel retains the awards and leaves these financial measures missing. Nominal amounts are used only within fiscal years or in ratios. [Financial coverage](tables/finance_coverage.md) · [NCES finance definitions](https://nces.ed.gov/ipeds/use-the-data/download-survey-material/2024/finance/package_5_85.pdf)

{md('financial_summary')}

The largest baseline-endowment quartile’s share of nonresident awards in the 2008 cohort fell from 38.3% in 2014 to 34.3% in 2019, even as its count rose from 14,660 to 20,427. Its share of other awards rose from 32.2% to 32.7%. The top and bottom capacity quartiles already differed by 0.49 pooled standard deviations in baseline nonresident share. Each post-period interaction interval for nonresident awards includes zero. The corresponding estimates for other awards also span zero. Reallocation is visible in market shares, but the data provide weak evidence that financing capacity determined it. The pre-reform placebo also shows a differential change by baseline STEM intensity. Positive or negative coefficients on other awards are insufficient to distinguish displacement, changing applications and cross-subsidies. [Shares and counts](tables/institution_shares.md) · [Finance and placebo regressions](tables/finance_interactions.md) · [Baseline differences](tables/baseline_differences.md)

## Publication gates and scope

| Gate | Evidence | Decision |
|---|---|---|
| Data integrity | Unique analysis keys and exact school totals for paired observations. The 2024 finance gap is explicit. | Pass for awards measurement. |
| Treatment history | Dated lists and official crosswalks recover earlier cohorts. No incident 2016 cohort exists in the contemporary dictionary. | Use the duration package for the 2016 contrast. |
| Pre-trends and confounding | The count model detects a pre-reform relative increase. Plausible differential drift changes the sign of the later contrast. | No-go for causal attribution to 2016. |
| Reporting and reallocation | Continuing cells and changing cell coverage both matter. Few flagged cells show exactly offsetting total counts. | Proceed with descriptive decomposition. Registrar evidence is needed for relabeling. |
| Institutional finance | Endowment, tuition dependence and STEM intensity predict baseline composition. Main interaction intervals span zero. | No-go for attributing responses to a binding budget constraint or a transfer to domestic students. |
| Novelty and welfare | The benchmark overlaps published work. IPEDS has no linked offer, filing, decision or actual start dates and no surplus measures. | No-go for a top-five causal or welfare claim from this design alone. |

The most informative next evidence for the proposed timing paper would link intended and actual start dates to application, decision and offer outcomes, including withdrawn matches. Identifying welfare losses requires credible variation in uncertainty and information on student, employer and university payoffs. Historical completion responses alone cannot supply these quantities or the effect of a university fee. [Earlier design review](empirical_design_review.md) · [Reproduction instructions](../scripts/README.md)
"""
# The narrative interprets the archived release. Rebuild numerical sections on a different vintage.
if digest(TAB/'source_members.md')!='e3b81941fb0b869bb2c1ca0cfe2ee6ee6ea9138e5a51ed401037888b5d2fe1d8':
    report=(f"# Independent reconstruction on a different source vintage\n\n"
            f"National panel: {national}. Institution panel: {school}. Each tuple gives row count, first year, last year, and observed years. "
            "The source inventory changed relative to the November 2026 audit. Review identification using the regenerated results before applying the release-specific publication decision.\n\n")
    for title,name in [('National benchmark','masters_benchmark_summary'),('Annual count model','count_event_study'),
            ('Pre-trend sensitivity','trend_sensitivity'),('Institutional financing','financial_summary'),('Program recoding','recoding_screen')]:
        report+='## '+title+'\n\n'+md(name)+'\n\n'
(AUD/'benchmark_and_identification_report.md').write_text(report)
for rel in re.findall(r'\]\(([^)]+)\)',report):
    if not rel.startswith('http'):assert (AUD/rel).exists(),rel
