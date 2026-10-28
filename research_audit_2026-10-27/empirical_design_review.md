# Empirical design feasibility review

Audit date: October 27, 2026. This is a design assessment, not a causal result or manuscript revision.

## Recommendation

The strongest immediately implementable public-data design is a **program-level event-study/triple-difference analysis of the 2016 STEM OPT policy package**, using IPEDS completions by institution, six-digit CIP, award level, and U.S. nonresident status. Its credible target is the relative response of international degree production and program composition, with pre-policy university finances as descriptive heterogeneity. It cannot identify a pure uncertainty effect, student credit constraints, or the causal effect of university financing capacity.

Use that design as a feasibility and mechanism-screening exercise. The stronger proposed paper about authorization timing and match destruction requires additional administrative records and a verified source of exogenous timing variation. Public data currently support constructing the national backbone and exploring implications; they do not make the ambitious timing estimand identified.

The novelty hurdle is substantial. Amuedo-Dorantes and Shih (2026), *OPT Reforms and the Relative Supply of STEM Skills*, already uses staggered 2008/2011/2012/2016 expansions to study degree completions. Its replication package is E248186V1. Thus even the proposed program-level pilot must begin as replication and extension, not be advertised as a new causal design. [AEA article](https://www.aeaweb.org/articles?id=10.1257/pandp.20261100), [replication deposit](https://doi.org/10.3886/E248186V1). A 2016 local-labor-market study also exists: Kwon, Lee, and Monras (2026), CEPR DP21224 / UPF WP1940, uses synthetic difference-in-differences based on pre-policy commuting-zone exposure and studies employment, firms, and innovation. A simple replication with more years would not be the proposed new contribution. [Primary paper](https://econ-papers.upf.edu/papers/1940.pdf), [CEPR record](https://cepr.org/publications/dp21224).

## What the available sources establish

### IPEDS

IPEDS completions report awards by CIP, award level, sex, and race/ethnicity classification, including a separate U.S. nonresident category. The public data catalog currently lists C2025_A, covering July 1, 2024–June 30, 2025. Awards are not individual enrollment or necessarily unique people. The nonresident category is broader than F-1 status; citizens and permanent residents should not be described collectively as native-born. Use first-major records for the main award count and separately document multiple-major sensitivity. Institution-level enrollment does not furnish a historical comprehensive six-digit-CIP enrollment panel. [NCES survey methodology](https://nces.ed.gov/ipeds/survey-components/ipedssurveymethodologyprint?section=2), [data catalog](https://nces.ed.gov/ipeds/datacenter/DataFiles.aspx?gotoReportId=7&surveyNumber=3&year=-1), [category definitions](https://nces.ed.gov/ipeds/report-your-data/race-ethnicity-definitions/).

### Public SEVIS microdata: an important opportunity with decisive restrictions

The OPT Observatory repository reports reliable continuous coverage for FY2006–2022; FY2023 is incomplete, and no equivalent 2024–2026 series is established. Its March 2026 update warns that employer records are cross-multiplied with authorization periods from FY2015 onward. Specific employer–authorization pairings cannot be recovered reliably. Cleaned files are preferable to the originally labeled release. The repository advertises roughly 25 GB of cleaned data. [Repository and update history](https://github.com/Institute-for-Progress/OPT-observatory).

The dictionary establishes that person IDs are only meaningful within a year's file; equal IDs in different years can identify different people. Files can contain a person's history, but the selection rule placing people in annual files remains a working interpretation. Scheduled program end dates do not confirm graduation. Authorization start/end dates are not receipt or adjudication dates. The listed columns do not supply a documented planned job-start date, offer-withdrawal date, premium-processing assignment, or a clean individual application-to-decision interval. Financial fields describe declared financing, not independently measured liquid wealth. [Data dictionary](https://raw.githubusercontent.com/Institute-for-Progress/OPT-observatory/main/data/data_dictionary.md).

The Observatory also uses a 2024 STEM list for its descriptive visualizations. Historical policy analysis must reconstruct eligibility at the relevant date. Its documentation distinguishes active OPT stocks, graduation-based participation measures, and ever-observed employer locations; those are not interchangeable measures of new employment. [Project methods](https://optobservatory.org/about).

Consequently, public SEVIS files may support careful institution/degree/cohort aggregation and authorization outcomes, but **authorization start minus scheduled program end cannot be labeled USCIS processing delay**. It mixes chosen dates, job search, different authorization types, and data errors. Nor can missing employer information be labeled unemployment.

## Candidate designs, ranked

| Candidate | Public-data feasibility | Main estimand | Decisive limitation | Recommendation |
|---|---|---|---|---|
| 2016 STEM reform, IPEDS program-level comparisons | High after classification and panel audit | Relative change in nonresident completions/composition in eligible programs | Bundled reform; differential international STEM demand; endogenous program classification | Preferred immediate pilot |
| 2016 reform, commuting-zone exposure | High to medium with additional geographic outcomes | Local reduced-form economic response | Direct overlap with Kwon et al.; exposure and local trends | Replication/benchmark, not flagship |
| 2022/2023 additions to eligible CIP list | Medium | Relative response of newly eligible fields | Nominations/endogenous selection; COVID recovery; short lagged completion follow-up | Secondary robustness/design development |
| Universities changing to STEM-designated CIP codes | High descriptively | Adoption and compositional shifts | Adoption chosen in response to student demand and finances | Outcome to explain, not an exogenous instrument |
| 2021 processing disruption and temporary relief | Low for causal timing analysis with current public records | Effect of relief/delay on surviving matches | Missing decision/offer dates; pandemic confounding; eligibility selection | Require new administrative data |
| 2023 premium processing rollout | Low with current records | Effect of access to faster adjudication | FY2023 SEVIS incomplete; no reliable subsequent public cohort microdata; uptake endogenous | Institutional partnership/prospective experiment |
| 2026 university fee proposal | Not yet a realized post-treatment design | Anticipation or eventual implementation effect | Proposal is not implementation; inadequate follow-up and concurrent policies | Institutional background/counterfactual only |

The 2016 rule replaced a 17-month extension with a 24-month extension: the incremental duration increase for already eligible students is seven months, not an additional 24 months. It also changed training plans, supervision, compensation and employer requirements. Its reduced-form coefficient is the effect of that package. [Official final rule](https://www.govinfo.gov/content/pkg/FR-2016-03-11/pdf/2016-04828.pdf).

The 2022 expansion added 22 fields after reviewing stakeholder nominations. That process makes unconditional random treatment assignment implausible. [DHS announcement](https://www.ice.gov/doclib/sevis/pdf/bcm2201-01.pdf).

Existing economics-program research also matters: Kim (2024) studies STEM-eligible economics-program adoption using IPEDS 2007/08–2021/22. This reinforces the need to separate new educational production from recoding existing programs. [Primary working paper](https://edworkingpapers.com/sites/default/files/ai24-1040.pdf).

## Preferred pilot specification

Construct institution u × harmonized program p × award level l × group g × completion year t, where g distinguishes U.S. nonresidents from other recipients. Define E_p using eligibility established before the 2016 reform; isolate programs whose eligibility does not change around that reform. Model award counts with an event-study PPML specification:

E[Y_uplgt | X] = exp[alpha_uplg + delta_ugt + lambda_plt + sum_k beta_k (E_p × Nonresident_g × 1[t-2016=k])].

Institution–year–group effects absorb university-wide international recruitment shocks; program–level–year effects absorb common domestic/international field demand shifts. Institution–program–level–group effects absorb stable differences. The coefficient still requires parallel *relative* international/domestic trends across eligible and comparison fields; international-specific STEM demand could violate that restriction. The estimator name does not solve that problem.

Use a count model because cells can be zero. Report levels, shares and extensive-margin program activity as complementary outcomes, with separate denominators. Diagnose dropped/separated cells in PPML. A stable incumbent-program sample reduces classification and entry issues but omits an economic response margin; analyze entry, exit and code changes separately rather than interpreting the stable sample as the total effect.

Primary pilot window: 2010–2019, with sensitivity to the anticipation period and exclusion of 2015–2016. This window avoids treating the pandemic as an ordinary continuation of the policy response. Master's programs provide the clearest completion timing; bachelor's effects mature near the pandemic and are harder to isolate. Later observations through the latest available year belong in long-run descriptive and separate robustness analyses, not automatically in one pooled causal coefficient. Do not pretend these award cohorts identify an enrollment-cohort treatment effect without program-duration and cohort evidence.

Financing heterogeneity should use pre-policy multi-year measures, standardized within comparable accounting sectors: tuition dependence, state appropriations, operating position, and unrestricted liquidity only when measured consistently. Interacting these with treatment identifies conditional response heterogeneity, **not the causal effect of a budget constraint**. Endowment stocks are not available cash. A separate credible financing instrument or institutional experiment would be required for that causal mechanism.

### Strongest feasible extension: institutional reallocation and financial heterogeneity

The primary new pilot estimand should be the difference in the policy-associated relative nonresident completion response between institutions with high versus low **pre-policy financial exposure**, conditional on prespecified program and institution characteristics. Implement a continuous interaction of standardized pre-2015 financial exposure with the event-study treatment; use quartiles only for presentation. Estimate measures separately before constructing an index. This tests whether response patterns vary by institutional finances; it does not identify how an exogenous dollar of liquidity changes output.

Add an accounting decomposition of changes into (a) within-incumbent-program volume, (b) institutions' changing shares within broad fields, (c) program entry/exit, and (d) CIP relabeling. Report changes in concentration and the distribution of completions across institutional types alongside total broad-field awards. A change in institutional shares can document reallocation but is not proof of inefficient misallocation: student preferences, educational quality, costs and employment surplus are unobserved. A finance-based structural model may organize these patterns, but welfare conclusions should be bounded unless those additional objects are identified.

This is the most feasible distinct empirical direction given present data. It remains a novelty hypothesis requiring comparison with the full Amuedo-Dorantes–Shih replication and university-finance literature, not a guaranteed publication contribution. The entire extended panel can be useful for institutional trends even when the cleanest pilot comparison is confined to pre-pandemic years.

## Pre-specified go/no-go checks

1. **Data integrity:** verify that keys are unique after the intended major/award filtering; distinguish reported zeros, nonreporting, non-offered programs, imputations and suppressed/missing values. Reconcile institution totals to official files. Track UNITID changes and parent/child finance reporting.
2. **Historical classification:** recover dated STEM lists and 2010/2020 CIP crosswalks. Freeze treatment before reform, exclude ambiguous many-to-many mappings in the main sample, and report sensitivity including them. Never apply the current STEM list retrospectively.
3. **Recoding audit:** track pairs of disappearing/appearing adjacent CIP programs within schools. Compare narrow-CIP changes with broad-field totals. If the apparent effect is mainly relabeling, report that mechanism and abandon the claim of increased total degree production.
4. **Design support:** tabulate pre-policy sample sizes and exposure; inspect event-study leads and confidence intervals; use economically meaningful bounds on pre-trend violations. A nonsignificant pre-trend test is not proof of parallel trends. Avoid choosing controls or windows based on the desired sign.
5. **Inference:** treatment varies nationally by field, so treating thousands of school–program cells as independent overstates precision. Assess clustering at policy/field exposure level, school dependence, small-cluster methods and sensitivity. Permutation inference needs a defensible assignment or exchangeability argument.
6. **Confounding:** assess 2011/2012 eligibility changes, the 2015 legal uncertainty, 2016 bundled requirements, source-country changes, differential STEM labor demand and recruitment, and pandemic exposure. Domestic students may be affected by cross-subsidies/capacity; do not assume they are entirely untreated.
7. **Mechanism discipline:** permit a financing interpretation only after observing financing responses or additional plausibly exogenous variation. Otherwise present heterogeneity as evidence consistent with multiple mechanisms.
8. **Novelty gate:** compare results against existing OPT duration, field-choice, program-adoption and commuting-zone papers. A statistically strong replication does not itself establish a top-five contribution.

## What would make the timing paper possible

Obtain deidentified, consistently linked graduation, DSO recommendation, I-765 receipt, adjudication, authorization start, premium-processing request, job offer, intended start, actual start, withdrawal, funding and employer contribution records. An observed offered job disappearing after a delay is still not a causal effect without an assignment design.

Administrative queue assignment could help only if documented to be as-good-as-random conditional on prespecified factors and unrelated to case difficulty. Office workload, application dates and realized processing duration should not be assumed valid instruments. The 2021 relief episode combined processing disruptions with pandemic shocks. The 2023 premium-processing rollout began March 6 for pending applications and April 3 for concurrently filed new requests; treatment selection and changing filing behavior are immediate concerns. [USCIS implementation account](https://www.uscis.gov/sites/default/files/document/reports/Signed_OMB_Cleared_USCIS_Response_to_CISOMB_2023_Annual_Report-7-25-24.pdf).

A randomized processing-fee subsidy with partner institutions could identify the effect of subsidized access; by itself it bundles financial relief and expedited adjudication. A lawful, ethical factorial design or credible separate variation would be needed to decompose liquidity and timing. Nothing in the current audit establishes institutional access, ethics approval or feasibility of such randomization.

## Bottom-line decision for the research sequence

Proceed now with the public panel, classification audit and 2016 pilot. Keep the timing/financing theory as a candidate mechanism. Do not revise the manuscript to claim that a pure uncertainty effect or three-party welfare loss has been empirically established. Advance the ambitious timing paper only after the missing dates and a defensible identifying variation are secured; otherwise narrow the empirical question and keep welfare counterfactuals explicitly bounded and model-dependent.
