# Scope: Implementation Track

## Architecture
- `main.py`: Entrypoint containing the custom lightweight agent framework and the 5 agent definitions.
- Custom Lightweight Agent Framework: Implemented in Python using standard libraries + `google-genai` / `pydantic`.
- `.env`: Database credentials file at project root.
- `psycopg2`: Database driver used by `Explorador de Datos` for connection validation.

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| 1 | Scaffold & Agent Setup | Create main.py, implement custom agent classes, and instantiate the 5 required agents. | None | DONE |
| 2 | PostgreSQL Integration | Configure Explorador de Datos to perform a dummy SQL connection validation using credentials from .env via psycopg2. | M1 | DONE |
| 3 | E2E Integration (Phase 1) | Wait for TEST_READY.md, run the full E2E test suite against the implementation, and resolve any failures. | M2 | IN_PROGRESS |
| 4 | Adversarial Hardening (Phase 2) | Use a Challenger to run Tier 5 adversarial checks, find coverage gaps or bugs, and fix them. | M3 | PLANNED |
| 5 | Forensic Audit | Execute the Forensic Auditor to verify clean implementation with no hardcoding or dummy bypasses. | M4 | PLANNED |

## Interface Contracts
### `main.py` CLI / Execution
- Entrypoint: `python main.py`
- Output: Execution logs detailing agents initialized, task distribution, and the database connection check results.
- Exit code: 0 on success, non-zero on error.
