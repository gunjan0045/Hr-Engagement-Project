"""Reproduce WorkPulse results from the supplied sample."""
import json
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.metrics import build_metrics, SAT_COLS

OUT = ROOT / 'reports'
KPIS = ['EngagementIndex','BurnoutScore','WorkLifeBalance','SatisfactionStability','WorkloadStress']


def summarize(group):
    high = group.BurnoutRisk.eq('High')
    return dict(n=len(group), engagement=group.EngagementIndex.mean(),
                high=int(high.sum()), high_pct=100*high.mean())


def compute(raw):
    df = build_metrics(raw)
    result = dict(employees=len(raw), fields=len(raw.columns), missing=int(raw.isna().sum().sum()),
                  invalid_ratings=sum(int((~raw[c].between(1,4)).sum()) for c in SAT_COLS+['WorkLifeBalance']),
                  left=int(df.Attrition.sum()), attrition_pct=100*df.Attrition.mean(),
                  below_50=int(df.EngagementIndex.lt(50).sum()), averages=df[KPIS].mean().to_dict())
    for col in ['Department','JobRole','OverTime','BusinessTravel','CommuteBand','JobLevel','Stagnant']:
        result[col] = {str(k): summarize(g) for k,g in df.groupby(col, observed=True)}
    roles = result['JobRole']
    result['role_rankings'] = {}
    for key in ['engagement','high_pct']:
        ordered = sorted(roles, key=lambda name: roles[name][key])
        result['role_rankings'][key] = dict(top=ordered[::-1][:3], bottom=ordered[:3])
    result['burnout'] = {}
    for level in ['Low','Medium','High']:
        group = df[df.BurnoutRisk.eq(level)]
        result['burnout'][level] = dict(n=len(group), pct=100*len(group)/len(df),
            left=int(group.Attrition.sum()), attrition_pct=100*group.Attrition.mean())
    result['status'] = {name: dict(n=len(g), **g[KPIS].mean().to_dict())
                        for name,g in df.groupby(df.Attrition.map({0:'Stayed',1:'Left'}))}
    result['correlations'] = {c: df.EngagementIndex.corr(df[c]) for c in
                              ['WorkLifeBalance','YearsAtCompany','YearsSinceLastPromotion']}
    return result


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    data = compute(pd.read_csv(ROOT/'data/employee_data.csv'))
    report = json.dumps(data, indent=2, allow_nan=False)
    (OUT/'findings.json').write_text(report, encoding='utf8')
    print(report)
