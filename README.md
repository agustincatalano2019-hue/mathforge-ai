# MathForge AI — Exact Mathematical Verification & Preference Data Engineering

**AI-assisted independent portfolio prototype · Agustín Marcelo Catalano Martins**

MathForge is a reproducible engineering laboratory for mathematical answer verification, synthetic problem generation, deterministic solver benchmarking, and construction of preference data for downstream AI training. It is not a trained language model. All artifacts are generated locally from code.

## Architecture

```mermaid
flowchart LR
  A[Seeded problem generator] --> B[Exact ground truth]
  A --> C[Three deterministic solvers]
  B --> D[Bounded answer verifier]
  C --> D
  D --> E[Benchmark and error records]
  D --> F[Training preference pairs]
  A --> G[Content-hash train/test split]
  G --> F
  G --> H[External prediction evaluator]
```

## Run locally

Python 3.10+; no runtime dependencies.

```bash
python -m unittest discover -s tests -v
python -m mathforge.pipeline --n 200 --seed 42
python -m mathforge.audit
python -m mathforge.report
```

Open `results/report.html` in a browser.

## Recorded results

| Metric | Measured result |
|---|---:|
| Synthetic problems | 2,400 |
| Solver decisions | 7,200 |
| Train partition | 1,859 |
| Held-out partition | 541 |
| Verified preference pairs | 2,050 |
| Heuristic baseline | 4.08% |
| Rounded baseline | 80.75% |
| Exact solver | 100% |
| Equivalent-answer audit | 1,200 / 1,200 |
| Invalid expression audit | 10 / 10 |
| Unit tests | 18 / 18 |

These metrics measure **structured deterministic solvers on synthetic templates**. The heuristic intentionally implements known mathematical mistakes, not a competitive external baseline. The exact solver receives structured parameters rather than parsing free-form questions; it is not a general mathematical reasoning model.

## Evaluate external predictions

Create JSON Lines with one object per held-out problem, e.g. `{"id":"42-rational-3","answer":"1/2"}` (illustrative ID; consult dataset for actual ID and answer format).

```bash
python -m mathforge.evaluate_external predictions.jsonl
```

Missing predictions count as incorrect. Duplicate IDs and non-test IDs are rejected. When evaluating a real model, export only prompts and IDs, not the ground truth or structured solver parameters.

## Data artifacts

- dataset.jsonl: prompt, family, parameters, exact expected answer, format and content fingerprint.
- preferences_train.jsonl: training-only prompt, chosen and rejected answer strings with provenance.
- decisions.csv: decision-level benchmark output.
- summary.json: aggregate and held-out metrics.
- audit.json: parser rejection and metamorphic checks.
- report.html: offline visual report.

The preference pairs are answer-only examples, not human preference labels or validated reasoning traces. No model weights were trained.

## Reliability and scope

A restricted AST parser permits bounded integer arithmetic, exact fractions and small integer powers. It rejects arbitrary function calls and attributes without using eval. Polynomial coefficients are compared exactly after removing trailing zeroes. Sets are order-insensitive; vectors are ordered. The parser does not accept arbitrary mathematical notation, decimals, irrational numbers, or natural-language explanations. The audit is not a security certification.

Docker and GitHub Actions are configured but were not executed during local development. See docs for methodology and interview defense.
