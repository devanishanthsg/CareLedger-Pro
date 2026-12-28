# M03 · Three independent feature plans

Monish proposes these research baselines for Nishanth's review. No scientific sign-off, clinical validation or runtime implementation is implied. Start from the [handover](../m02/m03-handover.md), [closeout](../m02/module-completion-report.md) and [reproduction guide](../m02/reproduction-guide.md).

## Population and clock

Keep [M02-04.1](../m02/eligibility-and-outcome-rules.md) and [M02-05.1](../m02/partition-manifest.json), seed 42. Counts below are eligible, training, validation and testing in order. Total 340,054. Never pool tasks.

- Diabetes · 249,049 / 177,891 / 35,579 / 35,579. At survey completion classify reported status, 2 versus 0 including pregnancy-only history, with 1 excluded. No temporal sequence relative to diagnosis, future incidence, prevalence inference or independent diagnosis. A small age-band and body-size baseline limits care proxies. Treatment may already have changed weight. Survey participation and ascertainment can bias every estimate.
- Heart · 303 / 216 / 43 / 44. Reconstruct existing angiographic status (1–4 versus 0) after intake history and resting admission pressure, before exercise testing or invasive assessment. This limited non-invasive workup assumes presenting pain history is available then. Verify collection order before operational use. Neither immediate arrival scoring nor future onset is supported. Referral selection and tiny evaluation sets constrain precision. Report uncertainty and avoid synthetic expansion.
- Readmission · 90,702 / 64,786 / 12,957 / 12,959. At index discharge among eligible diabetes encounters use demographics and preceding-year utilization. Classify recorded &lt;30 versus &gt;30 or NO. Day 30 is unresolved. Planned returns cannot be separated, follow-up can end early and other systems may miss returns. Preserve repeated eligible encounters within patient groups. No guarantee of real-time chart availability.

Before approval review subgroup coverage, measurement access, demographic proxies and an age-omitted sensitivity condition. Suppress small cells and avoid attributing disparities to biology. Fix designs before evaluation. Where actual timing conflicts with the clock, block that schema and seek review.

## Evidence key for the [matrix](feature-eligibility-matrix.md)

- D · [Teboul](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset) v1 [012 member](../m01/diabetes-acquisition-manifest.json), [selection evidence](../m01/dataset-candidate-assessment.md), [CDC 2015](https://www.cdc.gov/brfss/annual_data/annual_2015.html) and [codebook](https://www.cdc.gov/brfss/annual_data/2015/pdf/codebook15_llcp.pdf). Kaggle returned a shell in this review. Use the pinned derivative header and [source rules](../../machine_learning/preprocessing/schemas.py) for actual codes. CDC names identify underlying concepts only. No claim of a fully reproduced recode, precise BMI rounding or exact age cutoffs. Avoid interpreting raw BRFSS skip codes as released values.
- H · [UCI 45](https://archive.ics.uci.edu/dataset/45/heart+disease), detailed attribute numbers, [processed Cleveland only](../m01/heart-disease-acquisition-manifest.json). Keep original codes and decimal precision even where the catalogue summarizes a type differently.
- R · [UCI 296](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008), [Strack et al., Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3996476/) and [acquired CSV and dictionary](../m01/readmission-acquisition-manifest.json). Use the study for concepts and windows, actual headers for spellings and categories. The paper's analytic subset differs. Do not import its exclusions, drug count or coding assumptions.
- All · [aggregate audit](../m01/dataset-quality-report.md) and [M01 review](../m01/feature-eligibility-plan.md). No held-out profiling.

## Design choice

A uses source domains and fixed mathematics. Compact, reproducible and independent of client samples, it sacrifices adaptive scaling and detailed interactions. Choose A for all three first passes. D preserves uneven age bins, H avoids unstable estimates from 216 training cases, R compresses counts without learning site frequencies.

B could standardize by training mean and positive population SD under one locked state, rejecting zero variance pending review. Practical centrally, but pooled fitting changes information access. C could coordinate training counts, sums and squared sums under an approved privacy and numerical protocol. Rare clients, disclosure, precision loss and extra rounds make this premature. No statistics exchange. Treat B or C as separate experiments. Compare centralized and federated runs only with identical population, mapping and applicable state.

Follow the [transformation policy](transformation-policy.md), [client specification](federated-feature-specification.md) and [roadmap](implementation-roadmap.md).
