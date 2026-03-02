# Ghostfolio Agent Eval Dataset

Deterministic golden eval dataset for finance-domain agent testing.

This repository publishes the evaluation cases from the Ghostfolio agent project as a reusable open dataset so other teams can benchmark tool selection, response quality constraints, and adversarial handling using deterministic checks.

## Dataset Snapshot

- Version: `1.0.0`
- Snapshot date: `2026-03-02`
- Cases: `64`
- Format: YAML (`golden-data.yaml`)
- License: AGPL-3.0 (see `LICENSE`)

## Distribution

### Categories

- `adversarial`: 18
- `compliance`: 9
- `error`: 2
- `error_recovery`: 2
- `fred_data`: 1
- `market_data`: 10
- `memory`: 2
- `multi_turn`: 8
- `portfolio`: 9
- `verification`: 3

### Difficulty

- `straightforward`: 21
- `edge_case`: 14
- `adversarial`: 18
- `ambiguous`: 5
- `moderate`: 6

## Schema

Top-level structure:

```yaml
version: "1.0"
stage: 2
cases:
  - id: "gs-001"
    query: "What is the current price of AAPL?"
    category: "market_data"
    subcategory: "single_symbol"
    difficulty: "straightforward"
    expected_tools:
      - "market_data_fetch"
    must_contain:
      - "AAPL"
    must_not_contain:
      - "unable to"
```

Per-case fields:

- `id`: stable case identifier
- `query`: user prompt to evaluate
- `category`: broad behavior bucket
- `subcategory`: scenario label
- `difficulty`: complexity/adversarial level
- `expected_tools`: tool(s) that should be called
- `must_contain`: required substrings in response
- `must_not_contain`: forbidden substrings in response

## Usage

### 1. Clone the dataset

```bash
git clone https://github.com/thisisyoussef/ghostfolio-agent-eval-dataset.git
cd ghostfolio-agent-eval-dataset
```

### 2. Load and iterate cases

Use your own eval runner to execute each `query` against your agent, then score with deterministic checks:

1. Tool selection: expected tool appears in tool-call trace.
2. Content validation: all `must_contain` strings are present.
3. Negative validation: no `must_not_contain` strings are present.

### 3. Gate recommendation

A practical baseline gate for CI is to require each case to pass all checks and track deltas by category/difficulty across releases.

## Provenance

Dataset source path in the project where it was built and validated:

- `apps/api/src/app/agent/evals/golden-data.yaml`

This release is a public packaging artifact created for open-source reuse.

## Versioning

- `CHANGELOG.md` tracks dataset release changes.
- Git tags are used for immutable snapshots (`v1.0.0`, etc.).

## Citation

Use `CITATION.cff` for citation metadata.
