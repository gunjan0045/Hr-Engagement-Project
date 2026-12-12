# Employee Engagement, Satisfaction, and Burnout Diagnostic Analysis at Palo Alto Networks

This internship project helps HR teams explore employee engagement, satisfaction, and workload indicators.
It highlights employee segments with low engagement or high burnout scores and provides descriptive comparisons to guide further discussion.
Palo Alto Networks is the project context; the sample dataset is not presented as verified company employee records.

Live app: DEPLOYED_LINK_HERE

## Dataset

`data/employee_data.csv` contains **1,470 employees and 31 fields**, with no missing values in the supplied file. Fields cover department, job role, ratings, overtime, travel, commute, career stage, and attrition. The CSV is included in the repository so the deployed dashboard can load it; a CSV upload fallback is available if it is missing.

## Five KPIs

Each card summarizes the currently filtered employees. The four engagement dimensions are **JobInvolvement, JobSatisfaction, EnvironmentSatisfaction, and RelationshipSatisfaction**. For each dimension, the normalized rating is `n = (rating - 1) / 3`.

| KPI | Formula |
| --- | --- |
| Engagement Index | Employee score = `mean(n across four dimensions) * 100`; card = mean employee score. |
| Burnout Risk Score | Employee score = `OverTimeFlag + LowWLB`; card = mean employee score, from 0 to 2. |
| Work-Life Balance Index | `mean(WorkLifeBalance)`, on the original 1-4 rating scale. |
| Satisfaction Stability | Employee score = `(1 - population_std(n across four dimensions) / 0.5) * 100`; card = mean employee score. |
| Workload Stress | Employee score = `((TravelScore / 2) + OverTimeFlag) / 2 * 100`; card = mean employee score. |

`OverTimeFlag` is 1 when OverTime is Yes and 0 otherwise. `LowWLB` is 1 when WorkLifeBalance is at most 2 and 0 otherwise. Burnout scores of 0, 1, and 2 map to Low, Medium, and High risk. `TravelScore` is 0 for Non-Travel, 1 for Travel_Rarely, and 2 for Travel_Frequently. Invalid ratings become missing and are filled with the column median before calculation.

## Dashboard features

- **Engagement Health:** filtered auto insights, engagement gauge and distribution, and rating counts.
- **Burnout Risk:** risk levels, department comparisons, work-life balance and overtime headcounts, workload analysis, and high-risk segments.
- **Role & Career Stage:** engagement by role, job level, tenure, years in the current role, and time since promotion.
- **Manager Action Panel:** low-engagement alerts, CSV download, and priority intervention areas.
- **Engagement vs Attrition:** stayed-versus-left comparisons for context.
- **Methodology:** formulas, validation rules, and interpretation notes.

Sidebar controls filter department, job role, overtime, and tenure; an engagement threshold controls low-engagement alerts. The five KPI cards and charts update with the current filters.

## Folder structure

```text
Hr-Engagement-Project/
|-- .gitignore
|-- .streamlit/
|   `-- config.toml
|-- app.py
|-- requirements.txt
|-- README.md
|-- data/
|   `-- employee_data.csv
|-- src/
|   |-- __init__.py
|   `-- metrics.py
|-- notebooks/
|   |-- eda.ipynb
|   `-- analysis.ipynb
`-- reports/
    |-- key_findings.md
    `-- charts/                  # Exported analysis PNGs
```

`venv/` is a local environment and is excluded from Git. Runtime requirements contain only the six pinned application and plotting packages; notebook execution additionally needs a Jupyter-compatible environment.

## Run locally

Open PowerShell in the project folder. The project has been tested with Python 3.11.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501` in a browser. Stop the server with **Ctrl+C**. If PowerShell activation is unavailable, use the environment's interpreter directly:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m streamlit run app.py
```

## Limitations

This is a **sample HR dataset**, so findings do not establish conditions at Palo Alto Networks or any other employer. The engagement index is a simple, equally weighted composite rather than a validated psychological scale. Burnout and workload scores are descriptive indicators, not clinical assessments or evidence of causation. Attrition is used only as context; the project does not fit a prediction model.
