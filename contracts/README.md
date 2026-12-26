# Shared communication contracts

**Proposed v1.0** · REST prefix `/api/v1` · Shared approval pending

The [registry](contract-registry.md) indexes the 32 interfaces in the original
**G03-N — Complete Communication and Integration Contracts** planning report.
That report was supplied in the project conversation and is not bundled here.
The registry is a review index. Executable schemas, approved examples and
verified golden vectors remain future work.

Nishanth conditionally approved the proposal. Review the [six open corrections](corrections-register.md)
alongside the report before treating any affected interface as final.

## Change process

1. Identify the contract, current version, owner, producer, consumer and intended change.
2. Explain compatibility, migration, security and resource effects. Supply updated
   synthetic examples and identify the tests needed on each side.
3. Obtain explicit review from both owners for shared behavior. Record the decision
   and coordinate producer and consumer updates before adopting a new version.
4. Version breaking wire, artifact or cryptographic changes explicitly. Preserve
   the interpretation of retained historical evidence.

See the [shared workflow](../docs/development-workflow.md) for handling fixtures.
