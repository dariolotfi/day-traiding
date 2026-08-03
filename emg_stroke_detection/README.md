# EMG stroke vs. healthy classifier

Trains a classifier that predicts whether an sEMG (surface electromyography)
recording came from a stroke patient or a healthy subject, from the raw
8-channel workbooks used in this project.

## What this does, in one paragraph

Each patient's raw EMG signal is sliced into short, overlapping time windows
(200 samples by default). For every window, ~13 standard sEMG features are
computed per channel (mean absolute value, RMS, waveform length, zero
crossings, slope sign changes, Willison amplitude, skew/kurtosis, mean/median
frequency, ...) giving a 104-dimensional feature vector (8 channels x 13
features). A Random Forest is trained on these vectors to predict the
patient's group (healthy/stroke). Because there are only a handful of unique
patients, evaluation always holds out one *entire patient* at a time
(leave-one-patient-out), never a random split of windows -- see
["How much to trust this"](#how-much-to-trust-this) below for why that matters.

## The data format

Every `.xlsx` file has one sheet with repeating column blocks:

```
subject 1  (blank...)                                            subject 2 ...
Channel 1  Channel 2  ... Channel 8  Labels                       Channel 1 ...
<sample>   <sample>   ... <sample>   <gesture/rest code>          ...
```

Each block is 8 raw EMG channels plus a `Labels` column (the gesture/rest code
being performed at that sample, not the stroke/healthy ground truth). Blocks
are tagged with free text like `subject 1` or `day_1` -- in the 5 sample files
used to build this, some files organize blocks by day (`day_1`..`day_5`,
5 blocks) and others by an unrelated `subject 1`..`subject 10` numbering
(10 blocks). **The parser (`emg_stroke_ml.io.parse_emg_workbook`) auto-detects
blocks by scanning for `"Channel 1"` headers**, so it handles either layout,
any number of blocks, and files with or without a blank spacer column between
blocks, without needing to know in advance which convention a given file uses.

## Why a manifest, and not folder/filename conventions

**The spreadsheets never say whether a recording is from a stroke or healthy
subject.** That ground truth exists only in whoever's head organized the
original data collection. Guessing it from a filename would silently corrupt
every label in the dataset, so instead it's supplied explicitly in a manifest
CSV (`data/manifest/manifest_template.csv`) that maps each file (and,
if one file's blocks actually span more than one real person, each block
within it) to a `patient_id` and a `group` (`healthy` or `stroke`).

**Copy the template, fill in your real mapping, and point `train.py` at your
copy** -- do not train off the template as committed; its `group` column is
literally `REPLACE_ME` so a mistake here fails loudly instead of quietly
training on fabricated labels. See the comments at the top of the template
for the exact column meanings, including `block_pattern` for the case where
a "10 subject" file needs to be split across several real patients.

## Setup

```bash
cd emg_stroke_detection
python3 -m venv .venv && source .venv/bin/activate   # optional but recommended
pip install -e .
```

## Usage

1. Put your `.xlsx` files under `data/raw/` (gitignored -- patient data never
   gets committed).
2. Copy `data/manifest/manifest_template.csv` to e.g.
   `data/manifest/manifest.csv` and edit `patient_id`/`group`/`block_pattern`
   to match your real data.
3. Train + evaluate:

   ```bash
   python -m emg_stroke_ml.train \
     --manifest data/manifest/manifest.csv \
     --data-dir . \
     --output-dir artifacts \
     --classifier rf
   ```

   This prints a per-patient leave-one-patient-out report (window-level and
   patient-level accuracy, confusion matrix) and writes `artifacts/model.joblib`,
   `artifacts/cv_report.txt`, and `artifacts/run_config.json`.

4. Score a new recording with the trained model:

   ```bash
   python -m emg_stroke_ml.predict --model artifacts/model.joblib --file data/raw/new_patient.xlsx
   ```

   Prints a per-block and overall mean stroke probability plus the predicted
   group, as JSON.

Useful flags on `train.py`/`predict.py`: `--window-size` / `--window-step`
(samples), `--fs` (sampling rate in Hz, only affects the frequency-domain
features -- set this to your device's real rate), `--classifier`
(`rf` | `gb` | `svm` | `logreg`).

## How much to trust this

With only 3 healthy + 2 stroke patients (or however many your full dataset
has), this is nowhere near enough data to make a clinically validated
diagnostic model, and the pipeline is built to make that limitation visible
rather than paper over it:

- **Evaluation is leave-one-patient-out, not a random split.** A random split
  of windows would put windows from the same patient (often the same
  recording session) in both train and test. A model can then "solve" the
  task by recognizing that one patient's baseline noise/amplitude rather than
  anything about stroke pathology, and report inflated accuracy that
  evaporates on a new patient. Holding out one whole patient per fold is the
  only way to get an honest read with this few subjects, and even then, 5
  folds each with a single held-out patient is a noisy estimate -- a single
  atypical patient can swing patient-level accuracy by 20+ points.
- **Hand-crafted features + Random Forest, not a deep net, is intentional.**
  A CNN/LSTM over raw windows has more than enough capacity to memorize
  per-subject or per-session artifacts (electrode placement, skin impedance,
  recording day) with this few unique patients. The classical time/frequency
  feature battery used here is the standard, well-validated choice for sEMG
  gesture and biomedical classification precisely because it doesn't need
  thousands of subjects to generalize.
- **`--include-gesture-label` is off by default.** The `Labels` column
  records which movement/rest was attempted, not ground truth diagnosis. A
  patient's inability to complete certain movements is itself clinically
  relevant to stroke -- but folding the gesture code straight into the
  feature vector risks the model just learning "which gesture indices are
  present in this session" as a shortcut for "which patient/file this came
  from," rather than a genuine biomechanical signal. It's available to
  experiment with, but treat any accuracy gain from it skeptically.
- **Before trusting any number this prints, get more patients.** Treat the
  reported accuracy as a sanity check that the pipeline works end-to-end
  and a rough directional signal, not as a validated result -- that only
  comes from a much larger, ideally multi-site patient cohort.

## Project layout

```
src/emg_stroke_ml/
  io.py         parses the multi-block xlsx layout into per-block DataFrames
  features.py   sliding-window time/frequency-domain feature extraction
  dataset.py    manifest + parsed blocks -> (X, y, patient_ids) feature matrix
  model.py      pipeline, leave-one-patient-out evaluation, save/load
  train.py      CLI: manifest -> trained model + CV report
  predict.py    CLI: trained model + new file -> prediction
data/
  manifest/manifest_template.csv   copy and fill in for your real data
  raw/                             put your .xlsx files here (gitignored)
tests/          pytest suite against synthetic (fabricated) workbooks --
                real patient data is never used in automated tests
```

Run the test suite with `pytest` from this directory.
