# M01 Task 01 · Dataset research and candidate assessment

Monish · Peer review pending with Nishanth · Documentation only

## Outcome

The [shortlist](dataset-shortlist.md) recommends three independent studies. Start by reviewing reported diabetes status in the 2015 BRFSS three-class derivative. Retain Cleveland as a small heart disease pilot and UCI 296 as a diabetes-specific early readmission cohort. These are recommendations awaiting approval. The [comparison matrix](dataset-candidate-assessment.md) contains the citations, rights, file sizes and scientific limitations. The [requirements](dataset-requirements.md) cover validation design and three simulated clients. The [roadmap](dataset-selection-roadmap.md) defines decision gates.

## Method and evidence

Read shared workflow, tracker, project baseline, handoff and outstanding decisions on verified develop revision `eee0af6728ace5a04464d1f2a56f43e711b5e631`. The working tree was initially clean on the M15 branch at `d24ce8422c3175d81ec211219b023b0a4dc292c3`. The M01 branch was absent locally and remotely. Created it directly from origin/develop following the N03 integration merge. The develop tree does not include the later frontend feature branches. Their files remain in their own Git history.

Compared four official UCI records and variable catalogues, CDC survey documentation, the linked derivative publisher's metadata and file listing, Creative Commons terms, and the Detrano and Strack publications. Source estimates and future checks are separated. No participant rows, model results, file digests or exact extracted footprints were inferred. Citations are in the assessment.

## Verification record

- The structured UCI 891 binary label combines diabetes and prediabetes. The linked distributor's 012 v1 alternative distinguishes them. The year and description discrepancies prevent substituting the UCI record for a pinned derivative.
- Cleveland file compatibility remains unresolved across sites. Literature cohort counts are not treated as archive counts.
- Readmission evidence concerns eligible encounters. Patient grouping is mandatory where feasible. Day 30, censoring and diagnosis timing remain review items.
- All four UCI pages, four variable catalogues and both license pages answered HTTP 200. Kaggle rejected HEAD probes but its page and both metadata endpoints were readable by GET. The direct CDC probe was forbidden locally, while the CDC documentation was accessible through the research browser. PubMed returned a local interstitial and its abstract was available in indexed results. The PMC article page returned 200 locally and its indexed text was consulted.
- No dataset, environment, dependency, executable code, patient identifier value or secret was added. No model, build, preprocessing or acquisition was run. This branch contains documentation changes only. Validation covers links, content, staged paths, storage and Git publication. It cannot establish record-level quality or clinical utility.
- Initial M01 branch footprint before documentation was 58,566,943 logical bytes including Git and existing ignored files. Free space on D was 69,215,436,800 bytes. Budget ₹0. The execution receipt records final measurements and Git identity.

Next proposed action is Task 02 review of the diabetes endpoint and acquisition plan. No later task has started.
