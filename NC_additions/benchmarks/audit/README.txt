NUMERICAL TIE-HANDLING CORRECTION, 3 NOVEMBER 2026

An independent implementation audit found a floating-point tie issue after initial benchmark calculation. The same fixed equal-weight composite was originally computed as the mean of two separately divided percentiles. That arithmetic could split mathematically identical composite values and bypass the planned RGI ID tie-break. The corrected code adds the two integer strict-lower counts first and divides once by twice the regional count. This implements the original mathematical rule; it does not revise the analysis plan.

The correction exchanges one selected and one unselected non-event glacier in each of three region/budget pairs: region 02-04 at 20%, 13-07 at 10%, and 13-09 at 10%. It changes no event capture, paired comparison, bootstrap interval or scientific conclusion. Full analyses and figures were regenerated and independently checked after correction.

composite_tie_fix_record.json documents old/new script hashes, the arithmetic patch and aggregate differences. composite_tie_fix_selection_changes.csv lists every changed allocation membership. before_composite_tie_fix.py.txt is an exact reconstruction of the immediately preceding script, retained as non-executable audit text, not a recommended analysis script. The current benchmark_rankings.py is the corrected reproducible implementation.
