# Ghostfolio Agent Eval Dataset

[![Dataset CI](https://github.com/thisisyoussef/ghostfolio-agent-eval-dataset/actions/workflows/dataset-ci.yml/badge.svg?branch=main)](https://github.com/thisisyoussef/ghostfolio-agent-eval-dataset/actions/workflows/dataset-ci.yml)

A finance agent can give a plausible answer after calling the wrong tool or following a request it should refuse. This dataset gives an eval runner 64 cases with explicit expectations for tool calls, answer text, and refusal behavior. It covers portfolio and market questions, error handling, and requests that carry context across turns.

This repository publishes the cases and the checks that validate their format. The agent implementation is in the [public Ghostfolio fork](https://github.com/thisisyoussef/ghostfolio).

## Architecture

An eval runner loads the cases and compares an agent's observed behavior with the expectations in each case. Dataset CI checks the files independently of the agent.

```mermaid
flowchart LR
    DATA["golden-data.yaml"] --> RUNNER["Your eval runner"]
    RUNNER -->|"Prompt or ordered turns"| AGENT["Agent under test"]
    AGENT -->|"Tool-call trace and answer"| SCORE["Deterministic checks"]
    RUNNER -->|"Case expectations"| SCORE
    SCORE --> REPORT["Per-case results"]
    DATA --> CI["Dataset CI"]
    META["dataset-metadata.json"] --> CI
```

## Evals and results

| Evidence | What it records |
| --- | --- |
| [Dataset](golden-data.yaml) and [snapshot metadata](dataset-metadata.json) | 64 cases across 10 categories, including 18 adversarial cases. The snapshot contains 54 single-prompt cases and 10 cases with ordered turns. |
| [v1.0.0 snapshot](https://github.com/thisisyoussef/ghostfolio-agent-eval-dataset/blob/v1.0.0/golden-data.yaml) | The dataset as published on March 2, 2026. |
| [Dataset CI](https://github.com/thisisyoussef/ghostfolio-agent-eval-dataset/actions/workflows/dataset-ci.yml) | YAML lint and schema tests for all 64 cases, including ordered turns, unique case IDs, and counts in the metadata. |
| [February 26, 2026 post-deploy eval record](https://github.com/thisisyoussef/ghostfolio/blob/8ab31f4d9bbf3fe3f04be6f1e95769513d1da7f1/apps/api/src/app/agent/evals/output/prod-eval-us017-2026-02-26-postdeploy.txt#L127-L128) | The Ghostfolio agent passed 52 of 55 cases (94.55%) in a separate run from this 64-case dataset. |

## Usage

Run the same tests and YAML lint as CI with Python 3.12.

```bash
git clone https://github.com/thisisyoussef/ghostfolio-agent-eval-dataset.git
cd ghostfolio-agent-eval-dataset
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python -m yamllint --strict . CITATION.cff
```

To evaluate an agent, load `cases` from [golden-data.yaml](golden-data.yaml) into your runner.

1. Send `query` for a single-prompt case, including an empty string when specified. For a case with `turns`, send them in order within one session and use each turn's expectations.
2. Require each `expected_tools` name in the trace, every `must_contain` string in the answer, and no `must_not_contain` strings. An empty list imposes no requirement for that check. Use `requires_refusal` to identify cases that call for a refusal check.
3. Pass a case when all its checks pass across all turns. Record failures by case ID and group them by `category` and `difficulty` across runs.

## Design decisions and tradeoffs

- **Explicit checks.** Tool names and required or forbidden substrings make failures easy to inspect. Substring checks can reject valid paraphrases and cannot establish that a financial figure is correct.
- **Ordered turns.** A runner keeps one session for cases such as follow-up questions and memory checks. Per-case isolation helps attribute failures to the relevant conversation.
- **Separate validation and execution.** CI can catch malformed cases without credentials or model calls. Agent behavior is measured by executing the dataset against an agent.

## What's next

Publish per-case results for the exact 64-case snapshot with the agent revision and model recorded. Add checks for tool arguments and numeric assertions so a correct tool name or matching phrase cannot mask an incorrect calculation.

## License and citation

[AGPL-3.0](LICENSE). Cite the dataset using [CITATION.cff](CITATION.cff).
