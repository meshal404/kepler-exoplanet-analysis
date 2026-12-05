# Contribution and AI log

---

##  Meshal Ali Alshawi 446101256, data and Pandas

**Implemented**
- `data_loader.py`: `COLUMN_INFO`, `REQUIRED_COLUMNS`, `load_data`, `validate_columns`, `inspect_data`
- `cleaning.py`: `quality_report`, `clean_data`, `add_derived_columns`, `filter_dispositions`, `grouped_summary`, `save_clean`
- `data/source_and_license.md`
- `outputs/cleaned_data.csv`, `outputs/summary_results.csv`
- Notebook sections 2–4 
- Report part: "Dataset and processing"






---

##  Ahmed Ibrahim Ibrahim 446102328, OOP and NumPy

**Implemented**
- `analysis_tasks.py`: `AnalysisTask`, `CategorySummary`, `GroupComparison`, `run_all`
- `numeric_ops.py`: `to_matrix`, `standardize`, `group_mean_difference`, `correlation_matrix`
- Notebook sections 5–6 
- Report part: "Program design"

**AI use**





ChatGPT was used during development to help understand some Python and NumPy concepts, review the code, and identify possible improvements.

The suggested changes were reviewed and tested before being included in the project. The final implementation and project decisions were checked by the team.

---

##  Ali Basem Alrashed 446106946, visualization, integration and documentation

**Implemented**
- `plots.py`: `plot_distribution`, `plot_group_comparison`, `plot_correlation_heatmap`, `plot_main_answer` (Figures 1–4 in `outputs/figures/`)
- `analysis.ipynb`: overall structure, sections 1, 7 and 8, the raw vs log10 comparison in section 5
- `README.md`, `requirements.txt`, this log template
- `report/report.docx` and `report/report.pdf`: assembly, sections on decision and questions, results and figures, references, design revision



**Design revision :** the first plan was to rank features by raw Cohen's d. Checking it against the grouped medians showed that a few extreme false positives (radius up to ~200,000 Earth radii, depth above 1,000,000 ppm) inflated the standard deviations. Raw d made planet radius look like no difference (−0.05) and gave orbital period the wrong sign. We changed to comparing log10 values (radius d = −0.82) and show both scales in Figure 4.

**AI use** 

| Tool | Purpose | Summary of output | What I changed | How I checked it |
|---|---|---|---|---|
| Claude (Anthropic) | Write the plotting module and integrate the notebook | Generated `plots.py` (four Matplotlib + Seaborn figure functions), the notebook structure, draft explanations for sections 2–8, and the raw vs log10 comparison |  | Ran every notebook cell in order from a clean folder; compared each number in the text with the cell outputs; looked at every figure for overlapping labels, units and correct axes |
| Claude (Anthropic) | Draft README, requirements and report | Generated `README.md`, `requirements.txt`, this template and the report draft |  | Followed the README steps; checked report numbers against `outputs/effect_sizes.csv` and `outputs/summary_results.csv` |
