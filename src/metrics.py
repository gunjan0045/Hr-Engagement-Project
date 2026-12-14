import numpy as np
import pandas as pd

SAT_COLS = ['JobInvolvement', 'JobSatisfaction', 'EnvironmentSatisfaction', 'RelationshipSatisfaction']

def build_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Return an independent frame with validated ratings and dashboard metrics.

    Attrition: Yes=1, No=0. Ratings outside 1?4 become NaN, then column median.
    EngagementIndex: mean((rating-1)/3)*100 across SAT_COLS (includes JobInvolvement).
    SatisfactionStability: (1-population_std(normalized ratings)/0.5)*100.
    OverTimeFlag: Yes=1; LowWLB: WorkLifeBalance<=2; BurnoutScore: their sum.
    BurnoutRisk: score 0=Low, 1=Medium, 2=High.
    TravelScore: Non-Travel=0, Travel_Rarely=1, Travel_Frequently=2; unknown=0.
    WorkloadStress: ((TravelScore/2)+OverTimeFlag)/2*100.
    CommuteBand: distance <=5, 6?15, >15 (original cut boundaries retained).
    Stagnant: YearsSinceLastPromotion>=3; otherwise Recently promoted.
    """
    df = df.copy()

    # Attrition -> 0/1 (dataset me Yes/No ya 0/1 dono ho sakte hain)
    if pd.api.types.is_object_dtype(df["Attrition"].dtype) or pd.api.types.is_string_dtype(df["Attrition"].dtype):
        df["Attrition"] = df["Attrition"].str.strip().map({"Yes": 1, "No": 0})

    # Step 1: validate ordinal scales (1-4) and handle missing values
    for c in SAT_COLS + ["WorkLifeBalance"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
        df.loc[~df[c].between(1, 4), c] = np.nan
        df[c] = df[c].fillna(df[c].median())

    # Step 2: Engagement Index (0-100). Normalize 1-4 -> 0-1, then average
    norm = (df[SAT_COLS] - 1) / 3
    df["EngagementIndex"] = norm.mean(axis=1) * 100

    # Satisfaction Stability: 1 - spread across the 4 dimensions (max std = 0.5)
    df["SatisfactionStability"] = (1 - norm.std(axis=1, ddof=0) / 0.5) * 100

    # Step 3: Burnout risk = OverTime + Low WorkLifeBalance
    df["OverTimeFlag"] = (df["OverTime"].str.strip() == "Yes").astype(int)
    df["LowWLB"] = (df["WorkLifeBalance"] <= 2).astype(int)
    df["BurnoutScore"] = df["OverTimeFlag"] + df["LowWLB"]
    df["BurnoutRisk"] = df["BurnoutScore"].map({0: "Low", 1: "Medium", 2: "High"})

    # Step 4: Workload stress = travel + overtime intensity (0-100)
    travel_map = {"non-travel": 0, "travel rarely": 1, "travel frequently": 2}
    t = df["BusinessTravel"].str.replace("_", " ").str.lower().str.strip().map(travel_map).fillna(0)
    df["TravelScore"] = t
    df["WorkloadStress"] = ((t / 2) + df["OverTimeFlag"]) / 2 * 100

    # Commute bucket
    df["CommuteBand"] = pd.cut(
        df["DistanceFromHome"], bins=[-1, 5, 15, 1000], labels=["Short (<=5)", "Medium (6-15)", "Long (>15)"]
    )

    # Step 5: Career-stage / stagnation
    df["Stagnant"] = np.where(df["YearsSinceLastPromotion"] >= 3, "Stagnant (3+ yrs no promo)", "Recently promoted")
    return df

