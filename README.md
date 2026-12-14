# WorkPulse

WorkPulse is a Streamlit dashboard for exploring employee engagement, satisfaction and workload across departments, job roles and career stages.

Live app: LIVE_APP_LINK_HERE

## Key performance indicators

The dashboard averages individual scores across the selected employees. For each employee, normalize each of four ratings with `(rating - 1) / 3`. The ratings cover job involvement, job satisfaction, environment satisfaction and relationship satisfaction.

| KPI | Formula |
| --- | --- |
| Engagement Index | `mean(normalized ratings) * 100` |
| Burnout Risk Score | `OverTimeFlag + LowWLB` |
| Work-Life Balance Index | `mean(WorkLifeBalance)` across selected employees |
| Satisfaction Stability | `(1 - population_std(normalized ratings) / 0.5) * 100` |
| Workload Stress | `((TravelScore / 2) + OverTimeFlag) / 2 * 100` |

OverTimeFlag is 1 for overtime and 0 otherwise. LowWLB is 1 for a work-life balance rating of 2 or lower and 0 otherwise. TravelScore is 0 for no travel, 1 for rare travel and 2 for frequent travel.

## Dashboard pages

1. Overview
2. Engagement
3. Burnout
4. Roles & Career
5. Deep Dive
6. Manager Actions
7. Attrition
8. Methodology

## Folder structure

~~~text
app.py
views/
src/
data/
requirements.txt
.streamlit/
~~~

## Run locally

Run these commands from the project root in PowerShell.

~~~powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
~~~

## Limitations

WorkPulse uses a sample dataset. The analysis is descriptive and cannot establish causation. Attrition is used only as context.
