# MLOps Lab 6: DVC, a Real Reproducible Pipeline Instead of Single-File Tracking

**Course:** DADS 7305, MLOps, Northeastern University
**Original lab:** [`raminmohammadi/MLOps/Labs/Data_Labs/DVC_Labs/Lab_1`](https://github.com/raminmohammadi/MLOps/tree/main/Labs/Data_Labs/DVC_Labs/Lab_1)

## Overview

The original lab only ever demonstrates `dvc add` on a single static CSV
file: track one file's hash, push it to a remote, done. Its own README
lists an entire "Pipelines & Experiments" command section (`dvc stage
add`, `dvc repro`, `dvc dag`) and a "Metrics, Params, Plots" section
(`dvc metrics show/diff`, `dvc params diff`), but the actual walkthrough
never uses any of them. This submission builds what those sections
describe but never show: a real, 3-stage, dependency-aware, reproducible
pipeline (`prepare` -> `train` -> `evaluate`) on the same advertising
dataset used in this course's Airflow lab.

## What's different from the original lab

### Core modification: a real DVC pipeline, not single-file tracking

`dvc.yaml` defines three stages:

```
prepare (split data) -> train (fit LogisticRegression) -> evaluate (compute + track metrics)
```

Each stage declares its real dependencies (`deps`), parameters
(`params`, from `params.yaml`), and outputs (`outs` / `metrics`). This is
what makes DVC's actual defining feature possible: **DVC knows exactly
which stages need to rerun based on what actually changed**, instead of
either rerunning everything or nothing.

### Tested evidence, this session (continuing the same "gate" pattern as every lab this semester)

This time the "gate" isn't a model-quality threshold or an environment
flag, it's DVC's own dependency-hash-based reproducibility, exercised in
both directions:

- **Run 1**, `dvc repro`: all three stages execute for the first time.
- **Run 2**, `dvc repro` again with nothing changed: DVC reports every
  stage as `'<stage>' didn't change, skipping`, so no stage reruns,
  since none of their declared dependencies changed. See
  [`dvc-logs/repro-nochange.txt`](./dvc-logs/repro-nochange.txt).
- **Run 3**: change `prepare.test_size` in `params.yaml`, then
  `dvc repro` again. This time DVC correctly detects the changed
  parameter and reruns `prepare`, `train`, and `evaluate` (everything
  downstream of the change), while leaving nothing else untouched. See
  [`dvc-logs/repro-changed.txt`](./dvc-logs/repro-changed.txt).
- `dvc metrics diff` shows the resulting change in accuracy and ROC-AUC
  between the two parameter values, using the "Metrics, Params" feature
  the original lab's README lists but never demonstrates. See
  [`dvc-logs/metrics-diff.txt`](./dvc-logs/metrics-diff.txt).

### A practical scoping decision: local remote instead of GCS

The original lab's remote-storage walkthrough uses Google Cloud Storage,
requiring a new bucket and service account. Since this course's Terraform
lab (Lab 5) already covered real GCP credential setup in depth, this
submission uses a **local directory as the DVC remote** instead, to avoid
repeating that same setup for no new learning. DVC's storage backend is
swappable by design: switching this to a real GCS/S3 remote later is a
one-line `dvc remote add` change, nothing in `dvc.yaml` or the pipeline
scripts would need to change at all.

**Tested evidence:** `dvc push` to the local remote, followed by deleting
the local cache and `dvc pull` to restore it, confirming the push/pull
mechanism itself works correctly, just swapped to local storage. See
[`dvc-logs/push-pull.txt`](./dvc-logs/push-pull.txt).

## Prerequisites

- Python 3.9+
- [DVC](https://dvc.org/doc/install) (installed via `requirements.txt`
  below, or separately: `pip install dvc`)
- Git

No cloud account is needed for this submission's local-remote setup.

## Setup

```bash
git clone <this-repo-url>
cd <this-repo>
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

git init          # if not already a git repo
dvc init
```

`dvc init` will print that it created a `.dvc/` folder and may add some
entries to `.gitignore` automatically; that's expected.

## Running it

**1. Set up the local remote** (a sibling folder, outside this repo):

```bash
mkdir -p ../dvc-storage
dvc remote add -d localremote ../dvc-storage
```

**2. Run the pipeline for the first time:**

```bash
dvc repro
```

Expected: all three stages (`prepare`, `train`, `evaluate`) run in
order, ending with a printed metrics summary. `metrics.json` is
created.

**3. Run it again, with nothing changed:**

```bash
dvc repro
```

Expected: DVC reports every stage as already up to date
(`'prepare' didn't change, skipping` etc.) and reruns nothing.

**4. Change a parameter and re-run:**

```bash
# in params.yaml, change prepare.test_size from 0.3 to 0.5
dvc repro
```

Expected: this time all three stages rerun (since `prepare`'s input
changed, and `train`/`evaluate` depend on `prepare`'s output).

**5. Compare the metrics:**

```bash
dvc metrics diff
```

Expected: shows the accuracy/ROC-AUC difference between the two
parameter values.

**6. Push to the local remote, then restore from it:**

```bash
dvc push
rm -rf .dvc/cache
dvc pull
```

Expected: `dvc pull` successfully restores the cached pipeline outputs
from the local remote, proving the push/pull mechanism works.

**7. Revert the parameter change** (`prepare.test_size` back to `0.3`)
and commit the repo state with git as usual.

## What a fully successful run looks like

1. `dvc init` completes with no errors
2. First `dvc repro` runs all 3 stages, producing `metrics.json`
3. Second `dvc repro` (no changes) reruns **nothing**
4. After changing a parameter, `dvc repro` reruns all 3 stages
5. `dvc metrics diff` shows a real, non-zero difference
6. `dvc push` then `dvc pull` (after clearing the cache) restores
   everything with no errors

## Project structure

```
.
├── dvc.yaml                  # CORE MODIFICATION: the 3-stage pipeline definition
├── params.yaml                # prepare.test_size, prepare.random_state, train.C
├── requirements.txt
├── .gitignore
├── data/
│   └── advertising.csv        # raw dataset (same one used in this course's Airflow lab)
├── src/
│   ├── prepare.py              # stage 1: train/test split
│   ├── train.py                 # stage 2: fit LogisticRegression
│   └── evaluate.py              # stage 3: compute + write metrics.json
└── dvc-logs/                  # real terminal output from this submission's test run
    ├── repro-nochange.txt
    ├── repro-changed.txt
    ├── metrics-diff.txt
    └── push-pull.txt
```

(`data/prepared/`, `model/`, `metrics.json`, and `.dvc/` are created by
DVC itself when you run the pipeline, not included in this repo as
static files.)

## Author

Sree Rachnae Shyam ([@shyamrachna25](https://github.com/shyamrachna25))
