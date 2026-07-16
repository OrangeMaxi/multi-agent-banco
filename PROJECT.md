# Project: multi-agent-framework

## Architecture
- `main.py`: Main entry point. Instantiates and orchestrates 5 agents.
- Agents:
  - Analista Funcional (Functional Analyst)
  - Explorador de Datos (Data Explorer)
  - Ingeniero ETL (ETL Engineer)
  - Auditor QA (QA Auditor)
  - Especialista BI (BI Specialist)
- PostgreSQL Integration: One agent (e.g. Explorador de Datos or Ingeniero ETL) executes a dummy PostgreSQL connection check task.
- Test Suite: E2E opaque-box test suite verifying execution, instantiation of agents, and PostgreSQL connection task logging.

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| 1 | Exploration & Planning | Survey environment, packages, PostgreSQL details, select framework. | None | DONE |
| 2 | E2E Testing Track | Design and build the E2E test cases (Tiers 1-4) and runner. | None | IN_PROGRESS |
| 3 | Scaffolding & Agent Setup | Install dependencies, scaffold `main.py`, define 5 agents with dummy tasks. | M1 | IN_PROGRESS |
| 4 | PostgreSQL Connection Check | Implement PostgreSQL database connection verification task. | M3 | PLANNED |
| 5 | E2E Integration and Audit | Verify everything against the E2E tests, run Challenger tests, perform Forensic Audit. | M2, M4 | PLANNED |

## Interface Contracts
### `main.py` CLI / Execution
- Entrypoint: `python main.py`
- Output: Logs printing agents' execution, including agent roles, and PostgreSQL connection success/failure.
- Exit code: 0 on success, non-zero on error.

## Code Layout
- `main.py`: Boilerplate orchestration script containing agent definitions and dummy execution logic.
- `requirements.txt`: Python package requirements.
- `tests/`: Directory containing E2E test suite.
