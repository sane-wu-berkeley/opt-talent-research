# Paying before the job offer

**Financing, authorization risk, and the distribution of STEM OPT opportunities**

Sane Wu · University of California, Berkeley · Independent research draft · November 22, 2026

## Abstract

A graduate may have a valuable U.S. job prospect and still lack the cash or a committed employer to finance work authorization. An October 2026 proposal would require universities to pay $70,000 before an initial Optional Practical Training recommendation and $30,000 before a subsequent one. I combine historical changes in STEM work authorization with a model of liquidity, hiring deadlines and university capacity. Historical completion responses discipline a return-to-education margin. Public wage, finance and authorization data anchor selected inputs. In three specified economies, the fee reduces modeled enrollment in the exposed population by 10.1% to 37.2%; extrapolating the duration response gives reductions of 2.1% to 6.8%. In the baseline economy, the top financial-capacity quartile regains 1.6 percentage points of enrollment share while losing students in absolute terms. The modeled incidence depends especially on residual cash at graduation and on whether an employer can commit before the recommendation. Historical reforms leave both quantities unidentified.

**JEL** F22, I23, J24, J61. **Keywords** International students, work authorization, liquidity constraints, university finance.

## 1. Introduction

Who can pay for the right to start a job before a job exists? A student considering U.S. graduate school compares future earnings with the cost of education today. Years later, a university recommends work authorization, the student files an application, and an employer chooses how long to hold a vacancy open. A fee due at the recommendation date makes those separate decisions interdependent. The university can collect from a student with liquid savings. An employer can advance funds only if it is already present and can capture enough of the eventual surplus. A graduate who expects a high return can consequently abandon a match that all parties together would value.

The October 8, 2026 *Optional Practical Training Fees* proposal makes this timing economically consequential. Its initial and subsequent charges would be payable by the school before its designated official enters the recommendation. A school could seek other financing. An authorization issued too late for a particular hire would generally leave the fee with the government. The distinct $100,000 H-1B entry payment concerns another decision and population. I study the OPT fee schedule as a counterfactual and use historical work-rights changes to discipline the value of a longer employment horizon. [Proposed rule](https://www.govinfo.gov/content/pkg/FR-2026-10-08/html/2026-20660.htm) · [H-1B proclamation](https://www.govinfo.gov/content/pkg/DCPD-202600622/html/DCPD-202600622.htm)

Work on STEM OPT has established that duration can affect degree production, early retention, and the local distribution of skilled workers (Amuedo-Dorantes & Shih, 2026; Demirci, 2019; Kwon et al., 2026). Beine et al. (2023) distinguish graduates from the additional workers that education brings to a labor market. In the present model, a change in work duration informs a return to enrolling, while an advance payment also tests who can finance that return. Holmström and Tirole (1998) motivate the distinction between surplus and pledgeable income. Roth (1991) shows why the organization of entry-level hiring can affect matches, and Bloom (2009) distinguishes changes in uncertainty from changes in expected conditions. For universities, fiscal pressure can induce international recruitment and affect opportunities for domestic students (Bound et al., 2020; Shih, 2017). These studies motivate the mechanisms. None supplies a measured willingness by an employer to advance this fee.

## 2. Data and historical identification

The independently reconstructed national IPEDS panel contains 80,096 field-by-degree-by-year observations over 2004–2024. The first-major institution panel contains 2,615,304 observations. The most recent completions release used here is provisional. Detailed completions reconcile to paired institutional totals after separating major order and removing aggregate field labels. I use the ICPSR V1 deposit to verify national counts and reconsider treatment timing. Its Level 12 combines associate’s, bachelor’s, master’s and harmonized doctoral degrees. Certificates enter Level 15. The definition reconciles on all 26,803 available field-years. [Panel audit](benchmark_and_identification_report.md) · [Deposit verification](icpsr_v1_replication.md)

Historical treatment is first eligibility under the dated 2008, 2011 and 2012 STEM lists. The principal national comparison uses changes in nonresident master’s awards at treated fields relative to eligible comparison fields under historical coding. The pooled master’s coefficient is 0.1913 (SE 0.0580), in inverse-hyperbolic-sine awards. The corresponding pooled-degree estimate is 0.1667 (SE 0.0405). The master’s domestic coefficient is 0.0514 (SE 0.0417). Because the transformation accommodates zero counts, the coefficient need not equal an aggregate percentage change. The calibration transports this reduced-form moment to log modeled enrollment, assuming broadly stable completion propensities and composition. [Pooled estimates](tables/icpsr_pooled.md)

In 2016, the extension length increased from 17 to 24 months and the regulatory package also changed employer obligations. The master’s duration contrast is 0.0592 (SE 0.0494). Eligible fields experienced a 2015 jump of 0.1611 (SE 0.0315), before the longer extension. Of the 12,604 additional nonresident awards from 2014 to 2015, 11,507 were in continuing institution–field cells. By 2019, continuing cells accounted for 20,213 of 37,363 additional awards. Taxonomy changes, relabeling, entry and demand shifts can all move these counts. The institutional financial interactions have confidence intervals spanning zero. The evidence describes where growth occurred, while leaving the causal contribution of budget capacity unresolved. [Duration estimates](tables/masters_benchmark_summary.md) · [Cell accounting](tables/cell_accounting.md) · [Finance interactions](tables/finance_interactions.md)

## 3. Timing, liquidity and institutional supply

Let $S_i$ denote expected joint match surplus, $p$ the probability of authorization, $d$ the intended start, and $D$ the last date the employer will wait. A successful applicant works only if the processing time $\tau$ falls before $D$. Output then accrues from $\max(d,\tau)$ to the end of the work window. If $F$ is the upfront fee and $\rho$ is the refund share upon nonissuance, the expected payment is $R=F[1-(1-p)\rho]$. A graduate without a committed employer and with bargaining share $\beta$ must satisfy two thresholds,

$$
\beta S_i\ge R,\qquad \ell_i\ge F,
$$

where $\ell_i$ denotes residual liquid resources. Expected wages cannot pay the cashier today. With a committed employer, the firm can advance part of the charge, limited by its bargaining share, the chance of worker departure, and enforceable repayment. An employer’s ability to recoup an advance relaxes the cash threshold. A fee already paid when bargaining begins weakens the student’s position. The model permits both outright cancellation and changes in who enrolls in anticipation of that cancellation. [Formal model and proofs](../theory/main.pdf)

A logit enrollment margin maps anticipated student payoffs to demand. Realized seats depend on each program’s existing queue. An institution with excess applicants can replace a lost applicant until its queue is exhausted. I fix the starting top-quartile share at its 2019 value, 20,427/59,531, and use its 2014–19 relative log growth, 0.658, as a *local* ratio of supply responses under the assumption of equal demand shifts. The levels of slack, the shape of queues and the ability to finance fees remain model assumptions. The 2014 top-quartile share was 14,660/38,271. The difference between those shares is a separate benchmark for whether the fee would undo the historical shift. [Observed shares](tables/institution_shares.md)

## 4. Calibration and historical checks

Four occupations anchor the simulated wage distribution. The Department of Labor’s FY2024 legacy permanent-certification file contains 5,570 qualifying certified offers with a master’s minimum and prevailing level I or II. The median lower offer is $10,500 per month. Each draw retains its observed prevailing-wage level. Selection into permanent sponsorship may raise these offers relative to entry pay under OPT. USCIS reports non-premium OPT processing medians of 1.2 and 2.1 months for FY2023 and FY2024 through August, respectively. Among FY2023 decisions, post-completion and STEM approval shares were 97.25% and 98.31%. Decisions, recommendations and job starts have different denominators. [Wage cells](tables/calibration_wages.md) · [Public sources and definitions](calibration_input_audit.md)

Open Doors reports personal or family resources as the primary funding source for 54% of graduate students in 2025–26 and the U.S. institution for 41%. These observations cannot distinguish a family with $5,000 left at graduation from one with $100,000. I therefore vary median residual liquidity across $60,000, $25,000 and $10,000, and the probability of holding an offer across 0.6, 0.4 and 0.2. Processing dispersion, the employer deadline, repayment and outside pay also vary. The three regimes illustrate joint assumptions. They do not form a confidence interval or exhaust the possible outcomes. All money values use 2024 purchasing power; the proposed nominal charges enter as $65,059 and $27,883. [All structural inputs](tables/production_parameters.md) · [Graduate funding](tables/calibration_funding.md)

I normalize no-fee demand at the 12-month horizon to one-half and choose the logit scale and intercept to fit historical entry. The baseline scale is $368,488, a composite parameter in units of the modeled continuation payoff. The resulting 29-to-36-month prediction is 0.0666. Its empirical comparison is 0.0592 with a 95% interval of [−0.038, 0.156]. The common model response also masks heterogeneity across the 2008, 2011 and 2012 entry cohorts, whose separate estimates are 0.1006, 0.3227 and 0.3115. An interval wide enough to include zero gives a weak test of the model. [Targeted fit](tables/production_fit.md) · [Untargeted cohorts](tables/production_untargeted.md)

The main entry estimator uses some post-2015 outcomes. To remove that overlap, I repeat the fit using only 2004–14 awards and balance the fields only over those eleven years. The estimate is 0.1269 (SE 0.0551; 764 fields). Setting the relative queue response to one also removes the later share shift from this exercise. The baseline model then predicts 0.0574 for 2016. This is an outcome holdout constructed retrospectively. Wages and processing figures measured later still enter the transported model. Neither exercise tests the liquidity distribution against behavior under a large fee. [Date-restricted results](tables/production_cutoff.md)

## 5. Enrollment, selection and institutional reallocation

**Table 1. Enrollment and the top-capacity share under the proposed fee schedule**

| Friction regime | Duration-only enrollment change | Full enrollment change | Top share after fee |
|---|---:|---:|---:|
| Low | −2.1% | −10.1% | 35.1% |
| Baseline | −2.8% | −22.9% | 35.9% |
| High | −6.8% | −37.2% | 36.6% |

Enrollment refers to the modeled exposed population. The starting top share is 34.3%. The duration-only score applies the local no-fee response to the expected worker share of both charges and subjects demand to the same university queues. The full calculation evaluates finite cash requirements at the actual payment dates. [Full experiment](tables/production_extrapolation.md)

In the baseline economy, charging the fee with complete advance commitment and ample liquidity reduces enrollment by 2.94 percentage points. Restoring offer timing and limited commitment costs another 1.31 points. Restoring the assumed cash distribution accounts for the remaining 18.63 points. This ordered decomposition assigns interactions to the last friction introduced. Per 100 original enrollees, about 77.1 remain enrolled, 40.9 receive an initial recommendation, and 36.3 enroll but fail the timing or financing gates. The latter group has enough joint expected value to cover the price. Selection raises mean residual liquidity among recommended students from $40,828 to $64,598. Changing only baseline median liquidity from $10,000 to $60,000 moves enrollment retention from 73.8% to 84.0%. This identifies the assumption responsible for much of the result. [Mechanism decomposition](tables/production_mechanisms.md) · [Enrollment flows](tables/production_enrollment.md) · [Sensitivity grid](tables/production_sensitivity.md)

![Figure 1. Enrollment changes under the proposed fees. Each comparison holds the regime and university supply response fixed.](figures/production_fee_comparison.png)

The proposed fee under full pass-through moves enrollment share toward the top financial-capacity quartile in every regime. No regime regains the 2014 share of 38.3%. Baseline top-school enrollment falls from 34.3 to 27.7 per 100 original students; the rest falls from 65.7 to 49.4. A rising share can thus coexist with declining headcount at the wealthiest institutions. If top schools instead receive a dedicated appropriation sufficient to cover each initial fee, their baseline share reaches 40.8%. This is a financing experiment. The public accounts show that institutions have different assets. They do not establish that any institution has committed them to this use. [Institutional shares by design](tables/production_enrollment.md) · [Financial capacity by quartile](tables/calibration_finance.md)

![Figure 2. Top-quartile enrollment share by financing design. Vertical lines mark the observed 2019 and 2014 shares.](figures/production_institution_shares.png)

## 6. Welfare, uncertainty and policy design

I report welfare per original no-fee entrant in thousands of 2024 dollars. Global match welfare sums expected production and continuation surplus less the student’s risk premium. U.S.-resident welfare includes employers’ net payoffs, school operating margins, Treasury receipts, and a specified externality per working month. Treasury fees cancel in global resource accounting. The school proxy is two years of all-student net tuition revenue less average instructional expense per FTE. Its median is $4,041; the graduate sticker-price alternative is $13,340. Group-specific margins can be negative. Neither measure identifies the next nonresident student’s contribution. The accounting omits the value of alternative degrees, foreign production, and adjustments to equilibrium wages. [Welfare accounts](tables/production_welfare.md) · [Tuition-margin sensitivity](tables/production_margin.md)

Baseline full pass-through reduces the student’s expected match payoff by $359,733 and the aggregate risk premium per original entrant by $184,413. Student certainty-equivalent payoff therefore falls by approximately $175,320. Employers lose $353,397, schools lose $924 under the net-margin proxy, and the Treasury receives $36,461. Including the assumed domestic externality, the resident welfare change is −$346,978 and the global risk-adjusted match change is −$492,257. These large amounts include the expected value of multiple years of H-1B continuation. Removing that continuation and refitting the historical entry moment reduces the baseline global loss to $259,821 and the enrollment decline to 20.3%. Neither welfare valuation is an empirical estimate of national GDP loss. [Continuation sensitivity](tables/production_transport.md)

Dispersion has a distinct effect at a fixed mean. Under the baseline fee, holding the mean at 2.1 months and raising the assumed standard deviation from 0.75 to 2.5 months reduces enrollment by another 2.99 per 100 original entrants. Student certainty-equivalent payoff falls by $72,723, employer payoff by $38,559 and the school proxy by $121. Late decisions can destroy vacancies, prospective students anticipate that risk, and a smaller pool of enrollees reduces university receipts. The sign of a variance change depends on where the hiring deadline falls relative to the timing distribution. The reported changes are finite simulations under specified deadlines. [Fixed-mean uncertainty experiment](tables/production_uncertainty.md)

**Table 2. Financing alternatives in the baseline economy**

| Collection design | Enrollment per 100 original students | Top share | Receipts per original student, 2024 $k |
|---|---:|---:|---:|
| Upfront, full pass-through | 77.1 | 35.9% | 36.46 |
| Top schools cover the initial fee | 83.5 | 40.8% | 53.83 |
| Tuition-financed university pool | 93.9 | 34.8% | 83.82 |
| Post-employment payroll or hybrid | 97.1 | 34.6% | 86.60 |
| Employer payment at start | 97.1 | 34.6% | 86.60 |
| Delay-contingent initial refund | 76.6 | 36.0% | 35.16 |

Each design initially targets the same expected government take per comparable recommendation. Aggregate receipts differ because participation changes. Payroll collection respects a type-specific capacity over the first 12 months; the employer pays any remainder at the start. Payroll and employer collection have the same risk-neutral entry gate here and can have different risk-adjusted values. The pool collects a surcharge from enrolling students within each group that exactly covers expected payments, averaging $89,221 per current baseline enrollee. That alternative assumes access to financing at enrollment. It can simply move the barrier earlier if tuition borrowing is limited. Delay refunds insure against a missed start but require a higher initial face payment to preserve expected revenue per recommendation. [Financing accounts](tables/production_financing.md)

Holding *aggregate* receipts fixed changes the comparison. A baseline deferred schedule at 41.36% of the upfront schedule’s expected charge rates raises the same $36,461 per original entrant and retains 98.8 enrollees per 100. The modeled global certainty-equivalent gain over upfront payment is $498,821 per original entrant. The baseline refund design needs a multiplier of 1.066 and retains 76.2 enrollees. Under high friction, the evaluated refund schedules through three times the proposed rates failed to bracket the upfront revenue target. The exercise does not establish that the target is globally infeasible. [Aggregate-revenue comparisons](tables/production_budget_match.md)

Domestic graduates may gain seats at schools with replacement demand or lose opportunities if programs close. With no closures, a 25% replacement rate implies 0.29% more other awards in the baseline contraction. Reversing the historical gross new-cell share as a closure stress gives 11.08% fewer other awards with that same replacement rate. The latter assumption is especially demanding because first and last observed cells are imperfect indicators of true program entry and exit. The historical domestic estimate concerns a different intervention. Similarly, aggregate completions cannot identify employer exploitation, R&D relocation or innovation externalities. The model supplies no measured welfare gain from deterring exploitation. [Domestic accounting scenarios](tables/production_domestic.md)

## 7. What the evidence supports

A longer work horizon raises the expected return to U.S. graduate study. The historical completion evidence provides a quantitative discipline for that margin. It offers limited guidance about the much larger choice set created by an advance fee. In this model, the distinction changes both the magnitude of the enrollment response and which institutions gain share. The institution legally responsible for payment need not bear its economic cost.

The evidence supports a quantitative policy analysis conditional on financing and hiring assumptions. It does not support a causal estimate of the proposed fee, a national fiscal forecast, or a claim that a positive local historical effect measures the benefit of a particular fee design. The most informative additional data would link cash available before the recommendation, whether a binding job offer existed, the intended and latest acceptable start dates, the adjudication date, and the disposition of the offer. Those observations could distinguish a missing advance from a missed hiring window and test the mechanism that drives the estimates.

## Reproducibility and references

The simulation integrates both offer states over 65,536 applicants with common random draws. It verifies flow accounting, treasury and school budgets, and an analytic university supply integral against the reference code. A second seed and 32,768 draws change the estimated enrollment effect by less than 0.03 percentage points in every regime. The appendix documents conditional renewal, risk accounting, comparable denominators and the moments that the two-group model cannot reproduce. [Numerical validation](tables/production_validation.md) · [Computational appendix](production_methods.md) · [Formal theory and proofs](../theory/main.pdf) · [BibTeX](../theory/references.bib)

Amuedo-Dorantes, C., & Shih, K. (2026). OPT reforms and the relative supply of STEM skills. *AEA Papers and Proceedings, 116*, 351–355. [Article](https://doi.org/10.1257/pandp.20261100)

Beine, M., Peri, G., & Raux, M. (2023). International college students’ impact on the US skilled labor supply. *Journal of Public Economics, 223*, 104917. [Article](https://doi.org/10.1016/j.jpubeco.2023.104917)

Bloom, N. (2009). The impact of uncertainty shocks. *Econometrica, 77*(3), 623–685. [Article](https://doi.org/10.3982/ECTA6248)

Bound, J., Braga, B., Khanna, G., & Turner, S. (2020). A passage to America: University funding and international students. *American Economic Journal: Economic Policy, 12*(1), 97–126. [Article](https://doi.org/10.1257/pol.20170620)

Demirci, M. (2019). Transition of international science, technology, engineering, and mathematics students to the U.S. labor market: The role of visa policy. *Economic Inquiry, 57*(3), 1367–1391. [Article](https://doi.org/10.1111/ecin.12795)

Holmström, B., & Tirole, J. (1998). Private and public supply of liquidity. *Journal of Political Economy, 106*(1), 1–40. [Article](https://doi.org/10.1086/250001)

Kwon, S., Lee, J., & Monras, J. (2026). *The effect of retaining high-skilled international graduates: Evidence from the STEM OPT extension* (CEPR Discussion Paper No. 21224). [Discussion paper](https://cepr.org/publications/dp21224)

Roth, A. E. (1991). A natural experiment in the organization of entry-level labor markets: Regional markets for new physicians and surgeons in the United Kingdom. *American Economic Review, 81*(3), 415–440. [Paper](https://stanford.edu/~alroth/brithosp.pdf)

Shih, K. (2017). Do international students crowd-out or cross-subsidize Americans in higher education? *Journal of Public Economics, 156*, 170–184. [Article](https://doi.org/10.1016/j.jpubeco.2017.10.003)
