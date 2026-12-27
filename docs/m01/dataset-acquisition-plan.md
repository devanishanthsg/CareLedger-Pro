# M01 · Acquisition plan for review

**Planning only.** No acquisition approval is recorded. Follow the [decision record](dataset-selection-decisions.md) and complete a [manifest](dataset-manifest-template.md) for each retained artifact only after authorization.

## Release pins and rights

| ID | Publisher record | Original member | Published size and access |
|---|---|---|---|
| D | Alex Teboul, [Diabetes Health Indicators Dataset](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset), version 1, CDC BRFSS 2015 derivative | `diabetes_012_health_indicators_BRFSS2015.csv` | 22,738,151 bytes listed. Compressed size unknown. Public catalogue, file access not exercised. |
| H | Jánosi, Steinbrunn, Pfisterer and Detrano, [UCI 45](https://archive.ics.uci.edu/dataset/45/heart+disease), DOI `10.24432/C52P4X`, citation year 1989 | `processed.cleveland.data` | 125.9 KB collection download. Processed member size unknown. The 59.2 KB raw Cleveland listing is a different file. |
| R1 | Clore, Cios, DeShazo and Strack, [UCI 296](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008), DOI `10.24432/C5230J`, citation year 2014 | `diabetic_data.csv` | 18.3 MB listed. Shared UCI package 3 MB. |
| R2 | Same UCI 296 release as R1 | `IDS_mapping.csv` | 2.5 KB listed. Retain together with R1. |

**D.** [Publisher metadata](https://www.kaggle.com/api/v1/datasets/view/alexteboul/diabetes-health-indicators-dataset) reports public version 1 and CC0 Public Domain. The [file listing](https://www.kaggle.com/api/v1/datasets/list/alexteboul/diabetes-health-indicators-dataset) identifies the exact member. Retain credit to Teboul and [CDC BRFSS 2015](https://www.cdc.gov/brfss/annual_data/annual_2015.html), citation URL, release and transformation history for reproducibility. [CC0](https://creativecommons.org/publicdomain/zero/1.0/) does not impose a general attribution condition. The derivative's designation does not resolve other releases' terms. UCI 891 is contextual metadata only because the linked year and label descriptions differ.

**H and R.** Each repository page specifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain creators, title, DOI, source, notices and license link. Identify any changes, preserve prior notices, avoid implied endorsement and impose no additional license restrictions. The years above are citation years. No immutable numbered UCI release was established. Pin the reviewed snapshot by DOI, source, retrieval date and future archive and member digests. If an immutable release is required before approval, hold H and R until one is established.

## Future acquisition sequence

1. Record team approval of the particular study, use, license, cohort rules and resource allowance. Start with D alone. Do not interpret a successful catalogue request as permission or proof of anonymous file delivery.
2. Revisit the exact publisher page. Check version, member names, published dimensions, license and notices. Stop the affected source on release drift, access restrictions, sign-in requirement, fee, ambiguous rights or an unapproved alternate location. Keep any later authorized credentials in an approved external store. Never embed credentials, signed URLs or cookies in files, Git, logs or reports.
3. Before receiving any bytes, verify space and establish a restricted, non-synchronized local location outside the Git working tree. Plan separate immutable originals, temporary extraction and derived outputs. No folders or ignore rules are created in Task 02.
4. D: use the publisher's version 1 file selector for the 012 member only. If single-file access is unavailable, pause for a revised plan. Do not substitute a binary file or an unrelated mirror. H: use the official UCI 45 download and inspect the member list before extracting only processed Cleveland. R: use the UCI 296 download once and retain the exact CSV pair from that package. Retain license notices separately.
5. For each authorized artifact record the actual filename, UTC time, exact byte count and SHA-256 before transformation. For archives record the container separately. Reject unexpected members, unsafe paths, links, excessive expansion or overwrite attempts. Compare authoritative checksums if supplied. Without one, a local digest anchors subsequent reproducibility only. Investigate mismatches before proceeding.
6. Verify the inventory against the approved manifest. Defer row inspection to a separately authorized audit. Do not log records, transmit them to AI tools or a server, commit data or store transformed records on a blockchain. Approve retention and disposal with the team. Keep provenance reports free of private paths and identifiers.

## Capacity model

Use decimal MB and GB. The listed D member, R pair and two UCI packages together are roughly 44.17 MB, before the unknown processed H member, any D wrapper, working files or derived outputs. The full Kaggle listing totals 51,823,875 bytes across three files and is outside the proposed single-file scope.

| Proposed reservation | MB | Reason |
|---|---:|---|
| Staging and retained archives | 65 | Includes a provisional allowance for a D wrapper plus UCI packages |
| Selected extracted originals | 60 | Covers known members with headroom for H and publisher rounding |
| Temporary extraction and checks | 75 | One study at a time, avoid per-client copies |
| Future derived data, manifests and model artifacts | 300 | Planning cap pending audit and M03 design |
| Total additional envelope | 500 | Proposed upper budget, not a measured expansion ratio |

At a roughly 59 MB current checkout, this envelope would place working storage around 559 MB if fully used. Count off-repository data and caches too. Recalculate using actual free space, concurrent work and archive expansion before each stage. Stay near 3 GB overall, never exceed 4 GB and keep at least 1 GB free on each affected volume throughout. Replan before exceeding any reservation. Storage estimates do not establish peak RAM or training feasibility. Use local CPU and ₹0 only.
