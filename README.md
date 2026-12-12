# What Accuracy Reports Hide About Revisions After AI Advice

## Reproducing the analysis

This package reproduces a secondary analysis of two published aggregate tables. It contains no individual records or images from either study. Calculations need only Python 3.9 or newer. Rebuilding the plots also requires Matplotlib. The tested environment used Python 3.12.16 and Matplotlib 3.10.8.

Extract the archive, open a terminal in its directory and run the following commands. The analysis and checks require no network access. Use ordinary Python with assertions enabled.

```sh
python3 reproduce.py
python3 independent_check.py --all-intervals
python3 verify_rounding.py
python3 overall_check.py
python3 figures.py
```

The first script regenerates six CSVs in results. The next three test the calculations. The last regenerates the two PNGs included with this package. The current CSVs, validation outputs and figures are available without running Python.

## Inputs

The suffix of each source_cells.csv data column is the ordered triple of correctness scores H, A, F. These are the initial human answer, displayed AI recommendation and final human answer. One means correct under the source rule. Zero includes any answer scored incorrect, which may include a response in an uncertainty region. A change in score does not establish that the person adopted a recommendation.

- [Küper and colleagues (2025), Table 1](https://www.jmir.org/2025/1/e58660/#table1) supplies exact counts for 223 people completing 24 classifications each. The script uses the joint counts throughout. They imply 63.94% initially correct, compared with 63% in the narrative.
- [Küper and Krämer (2025), Study I, Table 2](https://doi.org/10.1080/10447318.2024.2348216) supplies percentages. The script assumes 244 people completed 24 equally weighted classifications each. It finds each compatible integer under nearest rounding with ties upward. All eight cells have unique solutions with no ties. The initial and final accuracy percentages within each advice group are recalculated from those cells. The value 415/1,220 rounds to 34.02%, whereas Figure 2 in the source shows 34.01%.

Both studies assigned five incorrect recommendations per person. The script checks the implied 19-to-5 split and the total in each task. The analysis does not use participant-level averages. The tasks are never combined into one effect estimate.

## Reading the outputs

- summary.csv contains trial and correct counts, pooled rates, bounds on each transition count, numbers of admissible tables and the first reversal thresholds. Suffix 1 means correct advice and suffix 0 means incorrect advice. The columns N, I and F denote total trials, initially correct and finally correct in that order.
- regimes.csv compares margins alone, an upper limit set to the source total, the exact pooled total and the full table. Each pair is ordered as repairs R and losses L.
- Dermatology_by_T.csv and Art_by_T.csv give extrema and the number of feasible tables for each attainable pooled change count. They supply Figure 1.
- precision.csv contains five combinations of reporting precision per study. The value 0 denotes whole percentages, 1 denotes tenths of a percentage point and exact denotes an integer count. It supplies Figure 2. Endpoint margins appear in the order N1, I1, F1, N0, I0, F0. The upper endpoint under whole rounding for art supplies the alternative table in Table 4.
- witnesses.csv contains complete eight-cell tables attaining selected endpoints at exact margins. Hypothetical alternatives illustrate the information lost in reporting. They are not additional participants, predictions or imputations.
- validation contains console output from separate arithmetic checks. The small-table check includes empty denominators. The exhaustive large interval check uses dermatology. The whole-percent check uses both tasks and counts possible loss values for each feasible repair count. The overall check adds the two rounded overall accuracies to the art display.

D is 100 times the repair rate minus 100 times the loss rate. Both counts have different opportunity denominators. Endpoints are in percentage points. The intervals describe compatible integer tables given specified information. They have no sampling interpretation.

## Checking another report

The optional calculator accepts six exact counts in the order N1 I1 F1 N0 I0 F0. Omit the last flag for margins alone. Supply one value for an exact total or two for an inclusive range. For instance, these examples use the dermatology margins.

```sh
python3 audit.py 4237 2853 2986 1115 569 490
python3 audit.py 4237 2853 2986 1115 569 490 --changes 230
python3 audit.py 4237 2853 2986 1115 569 490 --changes 188 240
```

The calculator requires actual first and final scores on the same trials. It cannot construct first judgments in a workflow that never elicited them. It reports an error for inconsistent counts or an empty opportunity group.

## Provenance

OpenAI ChatGPT with Codex agents assisted in developing the research question, locating and transcribing the published aggregate inputs, deriving and implementing the analysis, producing the figures, writing the article and performing two rounds of review. The checks here are computational cross-checks within that process. They do not constitute independent human peer review. No author verification or publisher approval is represented.
