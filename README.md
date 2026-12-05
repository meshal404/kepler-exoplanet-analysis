# Kepler Exoplanet Analysis

CSC 216 (Programming with Python) course project.
Team: Ali Basem Alrashed 446106946 · Ahmed Ibrahim Ibrahim 446102328 · Meshal Ali Alshawi 446101256

## Question and decision-maker

**Decision-maker:** a follow-up observation team deciding which Kepler candidates to prioritize for vetting.

**Main question:** Which signal features differ most between CONFIRMED planets and FALSE POSITIVES?

- **Supporting Q1:** How do the distributions of signal-to-noise ratio, transit depth, orbital period and planet radius differ by disposition?
- **Supporting Q2:** Which features are strongly associated with each other, so that they are not independent evidence?

**Short answer:** planet radius differs most (log10 Cohen's d = −0.82; median 2.17 vs 6.85 Earth radii), followed by transit depth (d = −0.46). Radius, depth and SNR are strongly correlated (r = 0.70–0.85), so they describe one property of the signal rather than three. Full reasoning, limitations and recommendations are in `analysis.ipynb` (section 8) and `report/report.pdf`.

## Folder structure

```
kepler-exoplanet-analysis/
├── README.md                     # this file
├── requirements.txt              # packages and versions
├── analysis.ipynb                # main notebook: loading -> cleaning -> analysis -> figures -> conclusions
├── data_loader.py                # load_data, validate_columns, inspect_data, COLUMN_INFO (Member A)
├── cleaning.py                   # quality_report, clean_data, add_derived_columns, filter, grouped_summary (Member A)
├── analysis_tasks.py             # AnalysisTask, CategorySummary, GroupComparison, run_all (Member B)
├── numeric_ops.py                # to_matrix, standardize, group_mean_difference, correlation_matrix (Member B)
├── plots.py                      # one function per figure (Member C)
├── data/
│   ├── cumulative.csv            # raw Kepler KOI table (local copy)
│   └── source_and_license.md     # source, access date, license, attribute meanings and units
├── outputs/
│   ├── cleaned_data.csv          # cleaned data (9,198 rows), recreated by the notebook
│   ├── summary_results.csv       # grouped summary per disposition
│   ├── effect_sizes.csv          # GroupComparison results (raw and log10 Cohen's d)
│   └── figures/                  # fig1 ... fig4 PNG files
├── report/
│   ├── report.pdf                # 4-6 page report
│   └── report.docx               # editable source of the report
└── contribution_and_ai_log.md    # who did what, reviews, AI use
```

## How to run

1. Open a terminal **in the project folder** (the notebook uses relative paths such as `data/cumulative.csv`).
2. Start Jupyter: `jupyter notebook` (or open the folder in VS Code / JupyterLab).
3. Open `analysis.ipynb` and choose **Kernel → Restart Kernel and Run All Cells**.

The run recreates `outputs/cleaned_data.csv`, `outputs/summary_results.csv`, `outputs/effect_sizes.csv` and the four figures in `outputs/figures/`.

The modules can also be run on their own: `python cleaning.py` prints the quality report and cleaning log and saves the cleaned data. `python cleaning.py <other_file.csv>` runs the same checks on another file without overwriting the outputs.

## Dataset retrieval

The analysis uses the **Kepler Objects of Interest cumulative table** (`cumulative.csv`, 9,564 rows × 50 columns) from the Kaggle dataset *Kepler Exoplanet Search Results*, published from the NASA Exoplanet Archive. One row is one Kepler Object of Interest (KOI).

If `data/cumulative.csv` is missing:
1. Download `cumulative.csv` from the Kaggle dataset page (https://www.kaggle.com/datasets/nasa/kepler-exoplanet-search-results).
2. Save it as `data/cumulative.csv`.

**License:** CC0 1.0 Public Domain (Kaggle version 2, 2017), so the raw and cleaned files can be shared. The source, reuse terms, NASA acknowledgment, and the meaning and unit of every attribute are in `data/source_and_license.md`.

## Responsible use notes

- The data contain no personal information.
- The results are descriptive associations within one catalog release, not causes and not a validated classifier.
- `koi_score` and the `koi_fpflag_*` columns come from the vetting process that produced the labels, so they are excluded from the analysis.
- AI assistance is recorded in `contribution_and_ai_log.md`.
