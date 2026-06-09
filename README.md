# test-folder

A multi-service BFSI demo app used as a static analysis test fixture.

Services
- `payments/`  — payment processing, fraud check, ledger
- `identity/`  — authentication, token management, KYC
- `common/`    — shared DB client, HTTP client, config, logger

Used by `sre_hig` diagnostic agent static pipeline to validate:
- call graph extraction
- cross-file import resolution
- instrumentation gap detection
- critical path BFS scoring
