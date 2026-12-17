POST HOC TEMPORAL PREDICTION IN HELD-OUT REGIONS

Scope
All 39 RGI second-order regions, all three specified models (B1, B2, FULL).
Historical catalogue reused after model development: this is NOT independent
external validation, and it is NOT a new prospective test.
Original archive and prior manuscript sources were read-only.

Primary outputs
regional_capture.pdf / .svg / .png: generated paired regional top-10% capture figure
  (manuscript Fig. 8; rendered copies are in the delivery figures/ folder).
aggregate.json: complete summary including selected C, convergence/fold checks,
  capture, paired differences, normalized conditional G and bootstrap intervals.
capture_summary.csv: model x budget (1%, 5%, 10%, 20%) capture and conditional CI.
regional_summary.csv: all 39 regions, including event-free regions and quotas.
paired_capture_differences.csv: fixed-prediction, paired event-region bootstrap.
predictions_fixed.csv.gz: held-out-region probabilities, NO outcomes.
rankings_fixed.csv.gz: score-only ranks, probabilities and normalized scores.
test_event_predictions.csv: the 28 historical test events and model ranks.
conditional_cluster_bootstrap.npz: 20,000 regional draws and fixed-score results.
fold_manifest.json and folds/: fitted model details and per-fold predictions.
analysis_plan.json / .sha256: timestamped decisions written before fitting.
input_sha256.json: original input files and hashes.
prediction_freeze.json: final 39-region predictions fixed before evaluation.
methods.txt / results.txt / caption.txt: suggested English manuscript additions.

Reproduction and package layout
The top-level scripts are the portable release copies, installed at
Supplementary_Software/NC_additions/regional_validation/. They default to the
surrounding Supplementary_Software source tree, with data under GLACIER_DATA_ROOT
(or Supplementary_Software/data if that environment variable is absent).
The original executed scripts are retained under executed_scripts/; their local
path defaults are historical provenance, not instructions for another computer.
The portable changes affect path defaults only. Run in a NEW output directory:

  export GLACIER_DATA_ROOT=/absolute/path/to/glacier-data
  python NC_additions/regional_validation/run_regional_validation.py prepare --out /absolute/path/to/new-output
  python -u NC_additions/regional_validation/run_regional_validation.py run --out /absolute/path/to/new-output --jobs 2
  python NC_additions/regional_validation/evaluate_regional_validation.py --out /absolute/path/to/new-output

The plot script reads outputs from its own directory; copy it into the new output
directory and run it there. Evaluation defaults to the bundled evaluation_labels.csv.gz and frozen
probabilities in figure_sources/statistics/data; no raw external archive is
needed to evaluate the saved predictions. It also accepts --labels and --frozen.
Explicit --source and --data override defaults. Set GLACIER_CODE_ROOT to override
the inferred source tree. Python dependencies: numpy, pandas, scipy, scikit-learn,
joblib and matplotlib. The original WP7/model_v2.py and its WP6 imports are needed.

Statistical interpretation
Allocation is exact ceil(f*N_region), sorted by descending p10 and ascending
rgi_id, and all models use the same budget. G normalizes each model's probabilities
within region before taking event-wise log ratios. The original p10 transformation
is retained for G; its invariance to a nonlinear transformation is NOT assumed.
No pooled cross-region calibration or causal claim follows from these outputs.
Bootstrap draws resample the 14 event-containing regions, with fixed predictions
and event-count weighting. They omit training/model-selection variability,
undetected events, and uncertainty in event-free regions. No permutation p-values
or refitted bootstrap have been added. These are descriptive post hoc intervals.
