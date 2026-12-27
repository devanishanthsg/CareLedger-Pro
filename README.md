# CareLedger-Pro

A blockchain-enabled federated learning research platform for multi-disease prediction.

## Development Team

- Monish — Frontend and Machine Learning
- Nishanth — Backend, Blockchain and Security

## Project Status

Under development.

The [FastAPI foundation](backend/README.md) and [MySQL design](database/README.md)
are integrated on `develop`. The [G05 prerequisite review](docs/development-workflow.md#g05-r3-prerequisite-review)
cleared N03 to begin under separate authorization. MySQL runtime verification
and end-to-end integration remain pending. The [single-validator prototype](https://github.com/devanishanthsg/CareLedger-Pro/pull/3)
is published separately.

## Research objective

Three simulated hospitals will train a common model while keeping patient
records local. Each hospital will start from the same verified global model and
submit numerical parameters. The coordinator will require all three compatible
updates, freeze the accepted set and use sample-weighted FedAvg.

The proposed ledger will record a commitment to the initial model, then the
resulting model hash and a Merkle root for each successful round. Models,
individual updates and raw records stay off-chain. Hospitals will run predictions
locally. Updates can still reveal information about training data.

The first milestone is an end-to-end **diabetes prediction** experiment.
Heart disease prediction and 30-day hospital readmission prediction follow
after the diabetes workflow has been validated.

## Planned technology

- React frontend and a Python FastAPI backend with Pydantic.
- MySQL, SQLAlchemy and Alembic, with a database-backed worker and transactional outbox.
- Scikit-learn, NumPy and Pandas for local training and weighted FedAvg.
- JWT, Argon2id, SHA-256 and Merkle inclusion proofs.
- CometBFT with a Go ABCI application. The prototype exercised CJ1 and
  Ed25519 with one validator. Four-validator feasibility, CLM1 and shared
  protocol approval remain open.

## Working together

Nishanth owns backend orchestration, APIs, persistence, security and ledger
integration. Monish owns dataset preparation, hospital simulation, training,
aggregation, model evaluation and React. Both review shared interfaces,
integration, experiments and documentation.

Use `main` for reviewed stable work and `develop` for integration. Future work
branches from `develop` as described in the [development workflow](docs/development-workflow.md).

The project targets local CPU execution at ₹0, without Docker or Kubernetes.
Aim for 3 GB per computer. Allow up to 4 GB only if at least 5 GB is available
and keep 1 GB free throughout installation, development and demonstration.

## Project documents

- [Project baseline](docs/project-baseline.md) and [module tracker](docs/module-tracker.md)
- [Proposed contracts](contracts/README.md) and [open corrections](contracts/corrections-register.md)
- [Outstanding verifications](docs/outstanding-verifications.md) and [Monish's review handoff](docs/monish-handoff.md)
- [Public configuration template](.env.example) with provisional local settings

**Research use only.** This prototype has no clinical validation. Do not use
its outputs for diagnosis, treatment or patient-care decisions.
