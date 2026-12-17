NATURE COMMUNICATIONS REVISION: ADDITIONAL ANALYSES, 3 NOVEMBER 2026

This directory contains two new post hoc analyses using the existing historical
catalogue. They do not supply independent external or prospective validation.
No existing manuscript text or original figure was changed by these analyses.
All analysis plans, source hashes, computed tables, bootstrap draws, regional
fold records and original executed scripts are retained. Rendered figures and
raw execution logs are omitted here; the figure scripts regenerate the figures.
The publication copies of the new figures are in the delivery's figures/ folder.

CONTENTS AND FIGURE MAPPING

benchmarks/
  Fixed area, relief and equal-weight area-relief rankings compared with frozen
  B0/B1/B2/FULL models at identical within-region allocation budgets.
  benchmark_rankings.py is the portable, corrected executed analysis.
  data/ includes the two compressed inputs; results/ includes all glacier ranks,
  event/region summaries, paired differences and conditional bootstrap draws.
  audit/ transparently records the floating-point composite tie correction.
  The correction preserves the original planned rule and changes only three
  selected/unselected non-event pairs, with no event-result or interval change.
  Generated figures/Fig7.pdf, Fig7.svg and Fig7.png map to manuscript Fig. 7.

regional_validation/
  Temporal models trained with each region entirely excluded, covering all 39
  regions. B1/B2/FULL fitting and inner selection records are retained in folds/.
  predictions_fixed.csv.gz is the frozen prediction table without outcomes.
  prediction_freeze.json and fold hashes document its pre-evaluation freeze.
  evaluation_labels.csv.gz makes saved-prediction evaluation self-contained.
  evaluate_regional_validation.py evaluates these saved predictions without fits.
  plot_regional_validation.py renders the regional comparison from its own folder.
  Generated regional_capture.pdf/.svg/.png map to manuscript Fig. 8.
  Top-level scripts are portable release copies. executed_scripts/ preserves
  the exact historical scripts, including their original local path defaults.

REPRODUCE THE NEW TABLES AND FIGURES WITHOUT REFITTING

Use a writable copy of Supplementary_Software and run these commands there:

  python NC_additions/benchmarks/benchmark_rankings.py
  python NC_additions/regional_validation/evaluate_regional_validation.py
  python NC_additions/regional_validation/plot_regional_validation.py

The benchmark uses its own bundled inputs. The regional evaluator also reads
figure_sources/statistics/data/frozen_evaluation.csv.gz from the existing
Supplementary_Software tree. No external raw-data archive is needed for these
three operations. These commands update computed outputs in the writable copy.
Both plotting scripts emit vector PDF/SVG and 1,200 dpi PNG; compact previews may
also be created during reproduction. Rename regional_capture to Fig8 when placing
it alongside manuscript figures. The benchmark supports --no-plot and --plot-only.

Numerical dependencies are NumPy and pandas; plotting also needs Matplotlib.
Strict pixel reproduction uses the recorded plotting versions and DejaVu Sans:

  Fig. 7: Python 3.12.7, NumPy 2.5.4, pandas 3.0.6, Matplotlib 3.11.2.
  Fig. 8: Python 3.12.7, NumPy 1.26.4, pandas 2.2.2, Matplotlib 3.9.2.

Different rendering versions can change pixels even with identical numerical
results. PDF timestamps and SVG-generated identifiers can also vary. Numerical
outputs and the pixels of both 1,200 dpi PNGs were checked in the release audit.

ISOLATED PORTABILITY CHECK

validate_portable_release.py copies these additions and the needed frozen table
into a fresh temporary directory, executes only the three no-refitting commands,
compares every recomputed CSV table and bootstrap array, checks summary numbers
and immutable prediction hashes, and checks regenerated PNG pixels against the
delivery's figures/Fig7.png and figures/Fig8.png. It leaves this package unchanged
unless an explicit --report path is supplied. Its own dependencies are NumPy,
pandas and Pillow. To use separate matching environments:

  python NC_additions/validate_portable_release.py \
    --benchmark-python /path/to/fig7-environment/python \
    --regional-python /path/to/fig8-environment/python

Optional --benchmark-pythonpath and --regional-pythonpath support additional
module directories; --figure-dir overrides the reference image folder.
portable_validation_report.json records the verified command environments,
scratch paths, numerical comparisons, fixed-prediction hashes and pixel checks.
No regional fits were rerun during this portability check.

OPTIONAL FULL REGIONAL REFITTING

run_regional_validation.py is supplied for a fresh reanalysis. It requires the
separate study-specific model inputs listed in the parent data_manifest.json:
WP6/units.csv; WP6/cov/climate_pop_dhdt.csv, chelsa_tterm.csv, iceboost_stats.csv,
iceboost_scale.csv; WP7/cov/cov_windows_v2.csv; WP7/catalog_v2/labels_v2.csv.
These inputs are not bundled in this release. Public product citations do not
substitute for the derived files. The parent source tree contains WP7/model_v2.py
and the required WP6 modules. Refitting additionally requires SciPy, scikit-learn
and joblib. Set GLACIER_DATA_ROOT to the separate data root and use a NEW output
directory; the archived plan and completed folds should remain unchanged:

  export GLACIER_DATA_ROOT=/absolute/path/to/glacier-data
  python NC_additions/regional_validation/run_regional_validation.py prepare --out /absolute/path/to/new-analysis
  python NC_additions/regional_validation/run_regional_validation.py run --out /absolute/path/to/new-analysis --jobs 2
  python NC_additions/regional_validation/evaluate_regional_validation.py --out /absolute/path/to/new-analysis

Copy plot_regional_validation.py into that new-analysis directory before plotting,
because it reads tables next to itself. --source/--data and GLACIER_CODE_ROOT can
override inferred locations. The default regional source root is the surrounding
Supplementary_Software folder; the default data root is its data/ subdirectory.

LINEAGE AND CHECKSUMS

copy_lineage.json records every copied file, source hash, release location and
intentional omission. release_lineage.json records final file hashes and any
release-only documentation or validation additions. Top-level regional scripts
come from the source package's portable/ directory; that duplicate directory is
omitted. The original release_script_sha256.json records the upstream layout,
where its portable/*.py entries correspond to the installed top-level scripts.
benchmarks/audit/source_package_SHA256SUMS.txt is the original source-package
manifest, including figure files omitted from this software-only copy.
NC_additions/SHA256SUMS.txt is the manifest for this assembled software package.
Absolute paths inside historical provenance records describe origins and are
not runtime dependencies of the no-refitting workflow.

INTERPRETATION

Budgets use exactly ceil(f * N_region) slots per region, with ascending RGI ID
tie-breaking. All 39 regions contribute allocation counts. The 20,000 paired
bootstrap draws resample the 14 event-containing regions with all their events
kept together and an event-weighted denominator recomputed per draw. Intervals
condition on fixed rankings/predictions, omit fitting and ascertainment
uncertainty, and are descriptive. They do not establish superiority, calibrated
failure probabilities, causal effects or prospective predictive performance.
