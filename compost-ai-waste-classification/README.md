# Compost AI — Data Accuracy Fixes

This folder holds a corrected version of the uploaded `Compost AI` notebook
(EfficientNet-B0 waste classifier trained on Kaggle's
[Recyclable and Household Waste Classification](https://www.kaggle.com/datasets/alistairking/recyclable-and-household-waste-classification)
dataset). The original notebook is unmodified elsewhere; this copy fixes
concrete data/pipeline problems found while reading it.

## Problems found and fixed

1. **Train/val/test leakage (the big one).** The split (old section 1.6) called
   `train_test_split` at the image level with no grouping. The dataset's
   `default` folders contain multiple near-identical studio shots of the same
   physical item (different crop/angle), and some `real_world` shots are also
   near-duplicates. A random image-level split can and does put near-duplicate
   images of the same item on both sides of the train/test boundary — the
   model doesn't have to generalize to earn credit on those test images, it
   just has to recognize a photo it (almost) already trained on. This inflates
   accuracy, unevenly across classes depending on how much near-duplication
   each class happens to have.

   New section 1.6 clusters near-duplicate images per class with an average
   perceptual hash (Hamming distance ≤ 5), and the split in section 1.7 now
   groups by that cluster id so no near-duplicate pair can straddle two
   splits. It also fixes a print-statement bug that labeled the test-set count
   as "Validation Dataset" a second time instead of "Test Dataset."

2. **Corrupted / mislabeled-format files.** The loader trusted the `.png`
   extension and fed everything straight into `tf.image.decode_png`, which
   fails (or misbehaves) on a file that isn't actually PNG-encoded. The new
   section 1.6 verifies every file's real format with Pillow and drops
   anything corrupted or mismatched before it reaches training.

3. **Blind spot in the visual audit.** Section 1.4 sampled 9 random images
   from only the first 9 of 30 classes (`sorted(...)[:9]`), silently skipping
   21 classes — including, by chance, several of the classes with the worst
   final accuracy. It now samples one image from every class.

4. **Root-cause evidence for the two outlier classes.** In the original run,
   `aluminum_food_cans` (45%) and `cardboard_packaging` (41%) scored 30-45
   points below every other class (next-lowest was ~81%). That gap is far more
   consistent with a dataset problem (ambiguous/mislabeled source images, or
   just less near-duplicate leakage propping up the other classes) than a
   modeling problem. A new drill-down cell after the confusion matrix
   (3.3.1) pulls each class's confusion-matrix row directly to show exactly
   what the model mistakes them for, instead of guessing from the heatmap.

5. **Documentation bugs:** "one of four disposal pathways" (only three are
   listed: `garbage`, `recycling`, `compost`); a markdown example referencing
   `curbside_recycling`, a pathway name that doesn't exist anywhere in the
   code (`DISPOSAL_MAP` only ever uses `recycling`); `carboard_*` typos;
   and a few other spelling fixes (`muncipalities`, `becuase`, `helf-out`,
   "he first thing").

## What's *not* fixed here

The training run and every evaluation number in sections 2-4 (accuracy,
confusion matrices, TFLite comparison) still reflect the **original, leaky
split** — they're kept as the historical baseline, with a note inserted right
after the corrected split cell explaining this. This environment has no GPU,
no copy of the dataset, and no network access to Kaggle, so the notebook
could not be re-executed here. Re-run sections 1-4 end-to-end on Kaggle to get
corrected numbers; expect macro accuracy to drop from the baseline as leakage
is removed, concentrated in the classes that benefited most from it.
