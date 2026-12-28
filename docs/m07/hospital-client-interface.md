# M07 hospital clients | Stage A

[Client](../../federated_learning/hospital_client.py) and [trusted preparation](../../federated_learning/scoped_dataset.py) are single-process research interfaces. Stage A exercises synthetic fixtures only. No REST contract or training method.

## Local lifetime

HospitalClient(site) validates sim-a, sim-b or sim-c. Only trusted preparation calls _prepare after authenticated exhaustion and assignment verification. Uninitialized → preparing → ready or failed. close() from any stable state releases references and closes permanently. Calls are sequential. No copying, pickling, concurrency or distributed identity support.

The local operation receives a client and the exact issued Scope. dataset(scope, partition="training") checks object identity and readiness. Equal-looking copies and handles from other clients fail. Scope carries site, task, scenario, feature ID, revision, width, feature digest, count, population type and M02 versions. metadata() exposes only site, lifecycle and ready context identifiers. Never expose the client or scope to the coordinator.

Features are finite float32 matrices. Labels use uint8, an integer type accepted by logistic.train, with both classes required. state.identity checks the registry. No parameter or serialization changes. Local bytes back independent read-only NumPy views. Closing prevents subsequent access through the client. Previously returned arrays can outlive closure, so callers must release them. Python private methods, operator flags and array protections cannot isolate hostile code or guarantee memory erasure.

## Reconstruction gate

verify_training requires separate explicit Task 04 approval. The fixed local root and private Task 03 receipt are used only after opt-in. M02 replay authenticates the frozen populations. One exhausted training stream per study supplies transient ordinal alignment, class counts, labels and expanded features. Pattern equality uses all original candidates. Readmission token equality is confined to one grouped operation. Partial buffers are never issued. Both smaller feature representations are checked against expanded prefixes row by row.

Use the unmodified Task 02 allocator, Task 03 audit and reverse-order authentication. Compare all site summaries against the private receipt before visiting each scenario. A matching aggregate cannot establish historical membership equality because Task 03 discarded assignments and fingerprints. Reuse one site index per scenario for both variants. Verify local arrays against the original selected positions and close each client in finally. Only timings and verified combination counts leave the trusted verification operation. No persistence in the interface itself.
