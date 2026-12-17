POST HOC SIMPLE-RANK BENCHMARKS - 3 NOVEMBER 2026

This folder is an additive analysis. No existing manuscript text, original research data, fitted model, or original figure was edited. Read plan.txt for the dated pre-computation decisions and copied-input SHA-256 hashes. New findings reuse the original evaluation outcomes; they are not independent validation.

Reproduce using Python 3.10+ with numpy, pandas and matplotlib:
  python benchmark_rankings.py
To compute data alone:
  python benchmark_rankings.py --no-plot
To regenerate figures from computed CSVs:
  python benchmark_rankings.py --plot-only

The script resolves all paths relative to itself and reads only the included data files. No network access, absolute research-data paths, model refitting, random rule tuning or G scores for simple rank scores are needed. The absolute source paths in input_manifest.json record provenance; they are not dependencies. requirements.txt lists the portable numerical and plotting dependencies. Exact run versions and source hashes appear in results/provenance.json and figures/figure_provenance.json.

INPUTS
  data/geometry_evaluation.csv.gz: glacier IDs, region, first-event label, static geometry.
  data/frozen_evaluation.csv.gz: same IDs, regions and labels, frozen probability predictions and original percentiles.
  input_manifest.json and plan.txt: origin and input checksums; analysis decisions fixed before computing these benchmarks.

NEW MANUSCRIPT MATERIAL (standalone; not inserted into existing text)
  new_results.txt: outcome-focused draft results.
  new_methods.txt: complete plain-math methods and limitations.
  fig7_caption.txt: complete standalone caption for the new figure.

MACHINE-READABLE OUTPUTS
  results/capture_summary.csv: seven methods by four equal-allocation budgets, capture and conditional bootstrap bounds.
  results/paired_capture_differences.csv: B2 minus area, relief, fixed composite and B1, including discordant counts and paired conditional intervals.
  results/event_level_results.csv: each event/method/budget, selection, rank, score and strict-lower percentile.
  results/region_level_results.csv: each of 39 regions/method/budget, allocated slots, events, captured events and cutoff ties.
  results/region_population.csv: 39 regional population and event counts, including no-event regions.
  results/all_glacier_rankings.csv.gz: all 132,195 glaciers with scores and deterministic ranks.
  results/percentile_compatibility.csv: legacy threshold allocations/capture compared with the equal-slot primary rule.
  results/tie_and_percentile_audit.csv: within-region ties and agreement of original stored versus recomputed model percentiles.
  results/conditional_cluster_bootstrap.npz: seed-fixed region draws, event denominators, every capture fraction, plus method/budget/region index labels. Shape of capture_fractions: replicate, budget, method.
  results/summary.json: combined structured results and caveats.
  results/provenance.json: analysis environment, script and plan hashes, input manifest and completed checks.

FIGURES
  figures/Fig7.pdf and figures/Fig7.svg: vector figure exports.
  figures/Fig7.png: 1,200 dpi PNG.
  figures/Fig7_preview.png: compact PNG for quick review.
  figures/figure_provenance.json: plotting environment and input hashes.

INTERPRETATION
The primary exact budget selects ceil(0.10 * N_r) glaciers in every region, with identical ascending RGI ID tie-breaking for all methods. It is distinct from the original percentile >= 0.90 convention. All 39 regions are allocated slots; conditional uncertainty resamples the 14 event-containing regions jointly across methods, with within-region events kept together and an event-weighted denominator recalculated for every draw. Do not interpret these intervals as fitting uncertainty, independent validation, causal inference or a superiority test. B1 includes population, region and area; it is not the pure area rule.

NUMERICAL IMPLEMENTATION AUDIT
  audit/composite_tie_fix_record.json documents a post-computation arithmetic correction preserving exact composite-score ties, with old/new script hashes and all affected selection memberships. Only three pairs of non-event glaciers exchanged allocation membership; all event outcomes and intervals remain unchanged. The original mathematical rule and analysis plan were preserved.
