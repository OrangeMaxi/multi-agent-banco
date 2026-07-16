# Scope: E2E Testing Track

## Architecture
- `tests/`: Directory containing all E2E test cases.
  - `tests/test_e2e_tier1.py`: Feature coverage test cases.
  - `tests/test_e2e_tier2.py`: Boundary and corner cases.
  - `tests/test_e2e_tier3.py`: Cross-feature combinations.
  - `tests/test_e2e_tier4.py`: Real-world application scenarios.
  - `tests/conftest.py`: Shared pytest fixtures and helper utilities (e.g., subprocess execution runner).
- `TEST_INFRA.md`: Requirements, test inventory, and execution guidelines at project root.
- `TEST_READY.md`: Acceptance report at project root containing test results and coverage checklist.

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| 1 | Design & Planning | Create `TEST_INFRA.md` and define test cases (38+ cases across 4 tiers). | None | IN_PROGRESS |
| 2 | Test Infra Setup | Create `tests/conftest.py` with runner utilities to run `main.py`. | M1 | PLANNED |
| 3 | Tier 1 & 2 Tests | Implement tests for Tiers 1 and 2 (30 test cases). | M2 | PLANNED |
| 4 | Tier 3 & 4 Tests | Implement tests for Tiers 3 and 4 (8 test cases). | M3 | PLANNED |
| 5 | Execution & Acceptance | Run test suite against scaffold, check compliance, write `TEST_READY.md`. | M4 | PLANNED |

## Interface Contracts
- The tests run `main.py` using `subprocess.run([sys.executable, 'main.py'], capture_output=True, text=True, env=...)`.
- The tests assert:
  - Exit code is 0 under normal execution (or mocked success).
  - Exit code is non-zero (or handles failure cleanly) when connection parameters are invalid.
  - Logs contains Spanish accent names of the 5 agents: "Analista Funcional", "Explorador de Datos", "Ingeniero ETL", "Auditor QA", "Especialista BI".
  - Logs show the PostgreSQL connection task execution and status.

## Code Layout
- `TEST_INFRA.md` (root)
- `TEST_READY.md` (root, created upon completion)
- `tests/conftest.py`
- `tests/test_e2e_tier1.py`
- `tests/test_e2e_tier2.py`
- `tests/test_e2e_tier3.py`
- `tests/test_e2e_tier4.py`
