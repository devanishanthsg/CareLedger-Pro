# G03 corrections register

All six corrections remain unresolved. The evidence column describes future
work. Recording an item does not establish implementation or approval.

| ID | Status | Contracts | Correction | Evidence needed for closure |
|---|---|---|---|---|
| C-FIX-01 | UNRESOLVED | C06, C08, C12 | Define distribution of the exact approved feature and preprocessing specification to hospital clients. | Jointly approved delivery, version and hash checks with mismatch handling. |
| C-FIX-02 | UNRESOLVED | C16, C17, C31 | Verify identical CJ1 canonical encoding between Python and Go using actual interoperability fixtures. | Independently compared canonical bytes and signing inputs, including malformed cases. |
| C-FIX-03 | UNRESOLVED | C11, C25 | Persist idempotency keys, request fingerprints and original command outcomes during database design and integration. | Reviewed persistence design plus replay, conflict and restart tests. |
| C-FIX-04 | UNRESOLVED | C06, C07, C20, C23 | Define exact recovery transitions when a hospital is disabled after the accepted submission manifest freezes. | Agreed transitions for aggregation, pending commitment and confirmed evidence that preserve the frozen manifest. |
| C-FIX-05 | UNRESOLVED | C18, C19 | Preserve trusted local RPC limitations. Do not claim independent cryptographic state verification unless implemented and verified. | Reviewed confirmation evidence and trust assumptions. Independent claims require separate proof implementation and tests. |
| C-FIX-06 | UNRESOLVED | C27, C28 | Finalize the hospital-local inference execution interface and its integration with Monish's frontend. | Jointly reviewed local data flow, model verification and UI behavior with no central patient inputs. |
