# Test Infrastructure Plan (TEST_INFRA.md)

This document defines the E2E testing strategy, environment requirements, directory layout, and the complete test inventory of **39 test cases across 4 tiers** for the Multi-Agent ETL Framework.

---

## 1. Objectives and Scope

The objective of the E2E test suite is to perform opaque-box validation of the `main.py` entrypoint. The suite ensures that the multi-agent system instantiates correctly, executes tasks sequentially, logs agent actions in the required format, parses `.env` configurations, and verifies PostgreSQL connection status.

All test cases are implemented using **pytest** and execute the orchestrator as a subprocess, verifying outputs and exit codes under different environmental conditions.

---

## 2. Environment Specifications

- **Python Version**: `3.14.6`
- **PostgreSQL Database**:
  - **Service**: `postgresql-x64-16` (Running locally on Windows host)
  - **Port**: `5433` (Not standard `5432`)
  - **Database Name**: `banco_db`
  - **User**: `postgres`
  - **Password**: `postgres`
- **Dependencies**:
  - `pytest>=9.1`
  - `psycopg2-binary>=2.9`
  - `python-dotenv>=1.0`
  - `pydantic>=2.0`
  - `google-genai>=2.0`

---

## 3. Test Directory Structure

```text
multi-agent-framework/
├── TEST_INFRA.md                # This test plan
├── requirements.txt             # Project runtime & testing dependencies
├── main.py                      # Multi-agent framework entrypoint
└── tests/
    ├── conftest.py              # Shared fixtures (env-mocking, subprocess runner)
    ├── test_e2e_tier1.py        # Tier 1: Feature Coverage (15 cases)
    ├── test_e2e_tier2.py        # Tier 2: Boundary & Corner Cases (15 cases)
    ├── test_e2e_tier3.py        # Tier 3: Cross-Feature Combinations (5 cases)
    └── test_e2e_tier4.py        # Tier 4: Real-World Scenarios (4 cases)
```

---

## 4. Shared Test Fixtures (`tests/conftest.py`)

To keep test code clean and isolated, `conftest.py` will provide the following fixtures:

1. **`run_main`**: A fixture that executes `main.py` as a subprocess with a customized environment dictionary. It returns a tuple `(exit_code, stdout, stderr)`.
2. **`temp_env_file`**: A context-manager fixture to create, modify, and delete a local temporary `.env` file during test execution, ensuring tests do not corrupt the developer's default configuration.
3. **`postgres_conn`**: A fixture that provides a direct psycopg2 connection to the database for setup/teardown and verification.

---

## 5. Test Case Inventory (39 Cases across 4 Tiers)

### Tier 1: Feature Coverage (15 Cases)
*Verifies basic requirements, happy paths, agent role initialization, and standard output log structures.*

| Test ID | Name | Objective | Assertions |
|---------|------|-----------|------------|
| **T1.01** | `test_agent_analista_initialization` | Verify Analista Funcional agent is instantiated and logged. | Log contains "Analista Funcional" and role "Functional Analyst". |
| **T1.02** | `test_agent_explorador_initialization` | Verify Explorador de Datos agent is instantiated and logged. | Log contains "Explorador de Datos" and role "Data Explorer". |
| **T1.03** | `test_agent_ingeniero_initialization` | Verify Ingeniero ETL agent is instantiated and logged. | Log contains "Ingeniero ETL" and role "ETL Engineer". |
| **T1.04** | `test_agent_auditor_initialization` | Verify Auditor QA agent is instantiated and logged. | Log contains "Auditor QA" and role "QA Auditor". |
| **T1.05** | `test_agent_especialista_initialization` | Verify Especialista BI agent is instantiated and logged. | Log contains "Especialista BI" and role "BI Specialist". |
| **T1.06** | `test_sequential_task_execution` | Verify all 5 tasks run sequentially in the correct order (1 to 5). | Logs show start/finish events in sequential chronological order. |
| **T1.07** | `test_exit_code_on_success` | Verify normal execution exits with code 0. | Subprocess exit code == 0. |
| **T1.08** | `test_logging_configuration` | Verify log format conforms to the standard configuration. | Logs include timestamp, logger name ("MultiAgentFramework"), and level. |
| **T1.09** | `test_db_check_execution_event` | Verify Explorador de Datos starts the PostgreSQL connection task. | Log contains "Realizar un perfilamiento inicial de los datos" or database connection checks. |
| **T1.10** | `test_db_connection_success_logging` | Verify success status is logged upon valid database connection. | Log contains confirmation of successful PostgreSQL connection. |
| **T1.11** | `test_simulation_fallback_mode_logging` | Verify fallback mode logs when `GEMINI_API_KEY` is not present. | Log contains "running in simulation mode" or similar indicator. |
| **T1.12** | `test_summary_report_header_presence` | Verify final report summary header is present in logs. | Log contains "Execution Summary of Multi-Agent Process:". |
| **T1.13** | `test_summary_report_components` | Verify summary contains details of all 5 agents. | Log includes each agent's name, role, and output preview in the summary block. |
| **T1.14** | `test_python_version` | Verify framework runs under Python 3.14 without syntax or runtime issues. | Execution succeeds with exit code 0 under Python 3.14. |
| **T1.15** | `test_requirements_validity` | Verify that packages in `requirements.txt` are readable and parsable. | File exists and can be parsed by `pkg_resources` or `importlib.metadata`. |

---

### Tier 2: Boundary & Corner Cases (15 Cases)
*Verifies system robustness when inputs, environment variables, or files are missing, malformed, or out of range.*

| Test ID | Name | Objective | Assertions |
|---------|------|-----------|------------|
| **T2.01** | `test_missing_env_file` | Verify execution behavior when `.env` file does not exist at project root. | Program either loads system env vars or fails gracefully with clear error log; exit code is handled. |
| **T2.02** | `test_empty_env_file` | Verify behavior when `.env` exists but is completely empty. | Graceful error logs highlighting missing database configuration keys. |
| **T2.03** | `test_db_host_invalid` | Verify behavior when `DB_HOST` points to an invalid/unresolvable host. | Logs capture connection error, exit code is non-zero (or connection failure logged clearly). |
| **T2.04** | `test_db_port_out_of_range` | Verify database port out of range (e.g. `99999`). | Logs capture port bounds error, exit code non-zero. |
| **T2.05** | `test_db_port_invalid_type` | Verify `DB_PORT` set to non-integer string (e.g. `abc`). | Subprocess captures value error or database parsing failure; logs error. |
| **T2.06** | `test_db_name_missing` | Verify behavior when `DB_NAME` is missing or invalid. | Log captures PostgreSQL database lookup error. |
| **T2.07** | `test_db_user_invalid` | Verify behavior when database user is invalid. | Log captures PostgreSQL authentication failure (e.g. "role does not exist"). |
| **T2.08** | `test_db_password_invalid` | Verify behavior when database password is incorrect. | Log captures authentication password error (e.g. "password authentication failed"). |
| **T2.09** | `test_missing_gemini_api_key` | Verify agent workflow when `GEMINI_API_KEY` is not in environment. | Fallback logs are triggered; execution completes successfully (simulation fallback). |
| **T2.10** | `test_empty_gemini_api_key` | Verify behavior when `GEMINI_API_KEY` is an empty string. | Key treated as absent; agent runs in simulation mode; no crash. |
| **T2.11** | `test_invalid_gemini_api_key` | Verify behavior when `GEMINI_API_KEY` is set to "invalid_key". | Google GenAI client catches API error, logs warning, and gracefully falls back to simulation mode. |
| **T2.12** | `test_db_connection_timeout_handling` | Verify DB check behavior under high connection latency or unreachable host. | Connection timeout is triggered within standard limits without hanging indefinitely. |
| **T2.13** | `test_special_characters_in_password` | Verify password with characters like `@#$:` is parsed correctly. | Connection is successfully established (no parsing/escaping errors). |
| **T2.14** | `test_agent_name_with_whitespaces` | Verify agent names with trailing/leading whitespaces do not break logs. | Logs handle whitespace sanitization or format without corruption. |
| **T2.15** | `test_empty_orchestrator_tasks` | Verify Orchestrator behavior when initialized with zero tasks. | Output logs show zero tasks running; exits gracefully. |

---

### Tier 3: Cross-Feature Combinations (5 Cases)
*Verifies interaction effects between different configurations and variable overrides.*

| Test ID | Name | Objective | Assertions |
|---------|------|-----------|------------|
| **T3.01** | `test_db_success_llm_simulation` | Valid database configurations, but no Gemini API key. | DB check passes (success log), LLM tasks fallback to simulated output. Exit code 0. |
| **T3.02** | `test_db_failure_llm_simulation` | Invalid database configurations, and no Gemini API key. | DB check fails (non-zero exit code or explicit fail log), LLM tasks run in simulation. |
| **T3.03** | `test_db_success_llm_api` | Valid database configurations, and valid Gemini API key. | DB check passes, LLM tasks execute using the GenAI client (no simulation logs). |
| **T3.04** | `test_env_vars_override_dotenv` | Verify environment variables take precedence over `.env` variables. | Specifying `DB_PORT=5432` in subprocess env overrides `DB_PORT=5433` in `.env`. |
| **T3.05** | `test_partial_db_config_combinations` | Check various partial configurations in `.env` (e.g. host and port defined but credentials missing). | Standard defaults are either applied or fail gracefully with clear validation logs. |

---

### Tier 4: Real-World Scenarios (4 Cases)
*Verifies end-to-end system execution in conditions replicating actual deployment environment changes.*

| Test ID | Name | Objective | Assertions |
|---------|------|-----------|------------|
| **T4.01** | `test_database_service_down` | Simulate database service outage (stopping service/blocking port). | Framework logs connection exception, fails connection check task, and handles exit state. |
| **T4.02** | `test_standard_operational_success` | Mimic production deployment with fully correct credentials. | Connects to `banco_db` on `5433`, runs all agents, prints final execution summary. Exit code 0. |
| **T4.03** | `test_api_client_transient_failure` | Simulate transient Google GenAI API rate limit / HTTP timeout. | Warning is logged, task falls back to simulation or retries, and overall execution continues without crash. |
| **T4.04** | `test_sequential_data_flow_integrity` | Verify output of preceding task can be read or is referenced by the next. | Task dependencies are maintained, log indicates task flow continuity. |

---

## 6. Execution Guidelines

### 1. Install Testing Dependencies
Ensure you are inside the virtual environment:
```powershell
C:\Users\Dicsys\.gemini\antigravity\scratch\etl-agentes-banco\venv\Scripts\Activate.ps1
```
Install `pytest`:
```powershell
pip install pytest
```

### 2. Run the Full Test Suite
Execute pytest from the `multi-agent-framework` directory:
```powershell
pytest -v
```

### 3. Run Specific Tiers
To run a specific tier of tests, execute:
```powershell
pytest -v tests/test_e2e_tier1.py
pytest -v tests/test_e2e_tier2.py
```

### 4. Code Coverage Check
To check the code coverage of the tests, run:
```powershell
pip install pytest-cov
pytest --cov=main tests/
```

---

## 7. Acceptance Criteria

1. **Tier Coverage**: All 39 test cases defined in Tiers 1-4 must run successfully.
2. **Subprocess Execution**: Tests must execute `main.py` dynamically and analyze console output/logs.
3. **No Hardcoding**: Tests must dynamically verify PostgreSQL connection status and agent names (in Spanish).
4. **Pass Rate**: 100% of non-adversarial/happy path test cases must pass.
