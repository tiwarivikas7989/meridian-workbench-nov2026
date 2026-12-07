# Meridian Case Intake Workbench

Meridian is a small Python application for reviewing delivery support cases. It
combines case, shipment, inventory, and note data; applies deterministic rules
to identify overdue open cases; and can attach a model-generated interpretation
of a note. The model provides suggestions only: Python's rules determine
whether a case needs attention.

## Request and data flow

The intended batch flow is:

```mermaid
flowchart TD
    A[settings.toml and environment] --> B[Load cases, notes, shipments, inventory]
    B --> C[Validate and build typed records]
    C --> D[Join records into one context per case]
    D --> E[Apply deterministic attention rules]
    E --> F{Open case overdue?}
    F -- No --> H[Build result row]
    F -- Yes --> G{Has a note?}
    G -- No --> H
    G -- Yes --> I[Get recorded or live suggestion]
    I --> H
    H --> J[Write outputs/attention_report.json]
```

In live mode, the AI client sends a bounded request to Anthropic. A model-call
error falls back to the recorded response for that note. Suggestions retain
their source note and call metadata; invalid or uncertain interpretations
require review.

The main code path is:

```mermaid
sequenceDiagram
    participant U as User
    participant Entry as __main__.py
    participant Pipe as pipeline.py
    participant Load as loaders.py
    participant Ctx as context.py
    participant Rules as rules.py
    participant AI as ai_client.py / llm_client.py
    participant Out as results.py and report

    U->>Entry: python -m meridian_workbench
    Entry->>Pipe: main()
    Pipe->>Load: Read cases, notes, shipments, inventory
    Pipe->>Ctx: Associate evidence with each case
    Pipe->>Rules: Decide attention from status and dates
    opt Case needs attention and has a note
        Pipe->>AI: Interpret the note
        AI-->>Pipe: Suggestion or recorded fallback
    end
    Pipe->>Out: Build and serialize result rows
    Out-->>U: attention_report.json and console summary
```

## Setup and commands

The project requires Python 3.11 or newer.

```bash
python -m pip install -e ".[dev]"
python -m meridian_workbench
```

The command is intended to write `outputs/attention_report.json` and print a
summary of flagged cases. Tests and quality tools are configured as follows:

```bash
pytest
ruff check src tests
mypy
```

### Configuration

`config/settings.toml` provides the default paths, batch date, AI mode, model,
prompt version, token limit, and timeout. Environment values override selected
settings:

| Variable | Purpose |
| --- | --- |
| `MERIDIAN_BATCH_DATE` | Date used by the attention rules (`YYYY-MM-DD`). |
| `MERIDIAN_AI_MODE` | `recorded` to use fixtures, or `live` to call the model. |
| `MERIDIAN_LLM_MODEL` | Model name for live calls. |
| `MERIDIAN_LLM_API_KEY` | API key required for live calls. |

For local use, copy `.env.example` to `.env`. `.env` is ignored by Git; do not
commit API keys. The checked-in default mode is `recorded`, which does not
require an API key.

## Repository file guide

### Root and project configuration

| File | Purpose |
| --- | --- |
| `README.md` | Project overview, data flow, setup, and file guide. |
| `pyproject.toml` | Build metadata, dependencies, and Ruff, mypy, and pytest configuration. |
| `requirements.txt` | Pip requirements-file entry point; installs this project and its pinned runtime and development dependencies. |
| `.env.example` | Safe template showing optional environment overrides; copy to `.env` for local secrets/settings. |
| `.gitignore` | Ignores the local `.env` file. |
| `.DS_Store` | macOS Finder folder metadata; not used by the application. |
| `.vscode/settings.json` | VS Code setting to load environment variables from an env file in the terminal. |

### `config/`

| File | Purpose |
| --- | --- |
| `config/settings.toml` | Default data/output/fixture paths, batch date, and AI request settings. `golden_dir` is configured here for reference/future use. |

### `src/meridian_workbench/`

| File | Purpose |
| --- | --- |
| `__init__.py` | Marks the package and provides its short docstring. |
| `__main__.py` | Command-line module entry point; delegates to `pipeline.main()`. |
| `config.py` | Loads TOML settings and `.env` overrides into the `Settings` dataclass; hides the API key from its representation. |
| `domain.py` | Defines typed records/enums for cases, evidence, shipments, inventory, decisions, suggestions, rejection records, and input ledgers. |
| `errors.py` | Defines the expected intake, data-quality, and reconciliation exception types. |
| `parsing.py` | Validates and converts text, dates, order statuses, unit counts, and decimal amounts. |
| `loaders.py` | Reads case, note, shipment, and inventory files; returns parsed records and ledgers tracking accepted/rejected input. |
| `context.py` | Groups a case with its related shipment, inventory record, and notes. |
| `rules.py` | Calculates days overdue and produces a deterministic attention decision; does not call the model. |
| `ai_client.py` | Builds the note interpretation prompt, validates model/fixture output, records metadata, and selects recorded/live/fallback behavior. |
| `llm_client.py` | Makes one bounded Anthropic API call and returns the text and usage metadata; raises typed errors for call failures. |
| `results.py` | Builds report rows from case facts and rule decisions, and converts suggestions into JSON-compatible dictionaries. |
| `pipeline.py` | Orchestrates loading, context building, rule decisions, optional note interpretation, output writing, and the console summary. |
| `dummy.py` | Commented learning examples for inheritance and composition; not used by the application. |
| `test_file.py` | Small manual loader/ledger demonstration; not part of the automated pytest suite. |
| `scratch_case.py` | Commented early exploration of reading CSV rows into a regular Python class. |
| `scratch_dataclass.py` | Commented examples exploring dataclasses, enums, and mutable default values. |
| `scratch_dict.py` | Commented dictionary-based case/status examples. |
| `scratch_keywords.py` | Commented examples for parsing dates and handling invalid records. |

### `data/`

| File | Purpose |
| --- | --- |
| `data/cases.csv` | Main case facts: case/order IDs, order status, and promised date. |
| `data/notes.json` | Free-text notes linked to cases; these are the evidence passed for interpretation. |
| `data/shipments.csv` | Shipment carrier, status, and last scan date keyed by order ID. |
| `data/inventory.csv` | Inventory SKU and on-hand unit count keyed by order ID. |

### `fixtures/`

| File | Purpose |
| --- | --- |
| `fixtures/recorded_responses.json` | Saved model-like responses keyed by note ID, used in recorded mode and as live-call fallback. |
| `fixtures/cases_bad_rows.csv` | Case rows containing malformed status/date examples for row-validation exercises. |
| `fixtures/cases_failure.csv` | Broader failure/quality-gate sample with invalid values, duplicate case IDs, and a non-calendar date. |

### `tests/`

| File | Purpose |
| --- | --- |
| `tests/test_domain.py` | Tests domain immutability, enum validation, independent batch lists, and the separation between suggestions and facts. |
| `tests/test_loading.py` | Tests input loading, note/context associations, and quarantine behavior for malformed case rows. |
| `tests/test_rules.py` | Tests closed, overdue, and due-today attention decisions. |
| `tests/check_ai_boundary.py` | Older standalone checks for recorded AI output and the rule/AI import boundary. |
| `tests/check_rules.py` | Older standalone assertions for the attention rule. |

### `outputs/` and packaging metadata

| File or directory | Purpose |
| --- | --- |
| `outputs/attention_report.json` | Example/generated report output. Its contents are a snapshot and may not match the current settings or source data. |
| `src/meridian_workbench.egg-info/PKG-INFO` | Generated package metadata, including project name, version, Python requirement, and dependencies. |
| `src/meridian_workbench.egg-info/SOURCES.txt` | Generated list of files included in the package source distribution. |
| `src/meridian_workbench.egg-info/dependency_links.txt` | Generated package-index/link metadata; empty when no extra links are configured. |
| `src/meridian_workbench.egg-info/requires.txt` | Generated runtime and optional dependency listing. |
| `src/meridian_workbench.egg-info/top_level.txt` | Generated list of importable top-level package names. |
| `src/meridian_workbench/__pycache__/*.pyc` | Python-generated bytecode cache for imported modules; not source code. |
| `tests/__pycache__/*.pyc` | Pytest/Python-generated bytecode cache for test modules; not source code. |

## Current implementation note

Some code and tests reflect different stages of the data-model migration. In
particular, the current loaders return `(records, ledger)` tuples, while
`pipeline.py` and `tests/test_loading.py` treat the case loader result as a
`CaseBatch`. The pipeline also passes the shipment and inventory loader results
directly to `context.py`, which expects dictionaries rather than those tuples.
Additionally, the inventory loader expects a `unit_value` field that is absent
from the checked-in `data/inventory.csv` and from the `InventoryInfo` dataclass.
Consequently, the documented end-to-end command and parts of the test suite
need these interfaces reconciled before they run successfully. This README
describes the intended flow and the current responsibility of each file; it
does not imply these integration gaps have been fixed.
