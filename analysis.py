import os
import sys
import pandas as pd
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8")

DATA_PATH = "data.tsv"
OUT_DIR = "outputs"


def load_data(path: str = DATA_PATH) -> pd.DataFrame:
    return pd.read_csv(path, sep="\t", encoding="utf-8")


def descriptive(df: pd.DataFrame):
    stats = df[["MonthlyRevenue", "Age", "TenureMonths", "SatisfactionScore"]].agg(
        ["mean", "median", "min", "max", "std"]
    )
    freq = {
        "PlanType": df["PlanType"].value_counts(),
        "Segment": df["Segment"].value_counts(),
        "Region": df["Region"].value_counts(),
    }
    churn_global = df["Churn"].mean()
    churn_by = {
        "PlanType": df.groupby("PlanType")["Churn"].mean(),
        "Region": df.groupby("Region")["Churn"].mean(),
        "Segment": df.groupby("Segment")["Churn"].mean(),
    }
    return stats, freq, churn_global, churn_by


def diagnostic(df: pd.DataFrame):
    sat_by_churn = df.groupby("Churn")["SatisfactionScore"].mean()
    tickets_late = df.groupby("Churn")[["NumTicketsLast6M", "LatePaymentsLast6M"]].mean()
    sat_band = pd.cut(df["SatisfactionScore"], bins=[0, 4, 7, 10], labels=["1-4", "5-7", "8-10"], include_lowest=True)
    churn_by_band = df.groupby(sat_band)["Churn"].mean()
    tickets_band = pd.cut(df["NumTicketsLast6M"], bins=[-0.1, 1, 3, 100], labels=["0-1", "2-3", "4+"], include_lowest=True)
    churn_by_tickets = df.groupby(tickets_band)["Churn"].mean()
    corr = df[["SatisfactionScore", "TenureMonths", "NumTicketsLast6M", "Churn"]].corr()["Churn"]
    churn_by_plan = df.groupby("PlanType")["Churn"].mean()
    return sat_by_churn, tickets_late, churn_by_band, churn_by_tickets, corr, churn_by_plan


def add_risk(df: pd.DataFrame) -> pd.DataFrame:
    score = pd.Series(0, index=df.index, dtype=int)
    score += (df["SatisfactionScore"] < 6).astype(int) * 2
    score += (df["NumTicketsLast6M"] > 3).astype(int) * 2
    score += (df["LatePaymentsLast6M"] >= 2).astype(int)
    score += (df["TenureMonths"] < 12).astype(int)
    score += (df["Autopay"] == 0).astype(int)
    df = df.copy()
    df["RiskScore"] = score
    df["RiskCategory"] = pd.cut(df["RiskScore"], bins=[-1, 2, 4, 100], labels=["Low", "Medium", "High"])
    return df


def churn_by_risk(df: pd.DataFrame):
    return df.groupby("RiskCategory")["Churn"].mean()


def prescriptive(df: pd.DataFrame):
    high = df[df["RiskCategory"] == "High"].copy()
    if high.empty:
        return high, high
    base_retention = 1 - high["Churn"].mean()
    retention_prob = min(base_retention + 0.30, 0.95)
    high["RetentionProbAfterOffer"] = retention_prob
    high["NetValueOffer"] = high["RetentionProbAfterOffer"] * high["ExpectedMarginNext6M"] - high["RetentionOfferCost"]
    high_sorted = high.sort_values("NetValueOffer", ascending=False)
    budget = 3000.0
    cost_cum = 0.0
    selected_rows = []
    for _, row in high_sorted.iterrows():
        if row["NetValueOffer"] <= 0:
            continue
        if cost_cum + row["RetentionOfferCost"] > budget:
            continue
        selected_rows.append(row)
        cost_cum += row["RetentionOfferCost"]
    selected = pd.DataFrame(selected_rows)
    return high_sorted, selected


def save_charts(df: pd.DataFrame, churn_by_plan: pd.Series, churn_by_band: pd.Series, churn_by_tickets: pd.Series):
    os.makedirs(OUT_DIR, exist_ok=True)

    plt.figure(figsize=(6, 4))
    df["MonthlyRevenue"].hist(bins=25, color="#3b82f6", edgecolor="white")
    plt.title("Distributie venit lunar")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "monthly_revenue_hist.png"), dpi=140)
    plt.close()

    plt.figure(figsize=(6, 4))
    churn_by_plan.sort_values().plot(kind="bar", color="#10b981")
    plt.title("Churn pe plan")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "churn_by_plan.png"), dpi=140)
    plt.close()

    plt.figure(figsize=(6, 4))
    churn_by_band.plot(kind="bar", color="#f59e0b")
    plt.title("Churn pe benzi de satisfactie")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "churn_by_satisfaction_band.png"), dpi=140)
    plt.close()

    plt.figure(figsize=(6, 4))
    churn_by_tickets.plot(kind="bar", color="#6366f1")
    plt.title("Churn pe benzi de tichete (6M)")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "churn_by_tickets_band.png"), dpi=140)
    plt.close()


def build_report(stats, freq, churn_global, churn_by, sat_by_churn, tickets_late, churn_by_band, churn_by_tickets, corr, churn_by_risk, selected):
    lines = []
    lines.append("Churn global: {:.1f}%".format(churn_global * 100))
    lines.append("\nStatistici descriptive:")
    lines.append(stats.round(2).to_string())
    lines.append("\n\nFrecvente plan:")
    lines.append(freq["PlanType"].to_string())
    lines.append("\nFrecvente segment:")
    lines.append(freq["Segment"].to_string())
    lines.append("\nFrecvente regiune:")
    lines.append(freq["Region"].to_string())
    lines.append("\n\nChurn pe plan / regiune / segment:")
    lines.append((churn_by["PlanType"] * 100).round(1).to_string())
    lines.append((churn_by["Region"] * 100).round(1).to_string())
    lines.append((churn_by["Segment"] * 100).round(1).to_string())
    lines.append("\n\nSatisfactie medie churn vs non:")
    lines.append(sat_by_churn.round(2).to_string())
    lines.append("\nTichete si plati intarziate medii (churn):")
    lines.append(tickets_late.round(2).to_string())
    lines.append("\nCorelatii cu churn:")
    lines.append(corr.round(3).to_string())
    lines.append("\nChurn pe benzi de satisfactie:")
    lines.append((churn_by_band * 100).round(1).to_string())
    lines.append("\nChurn pe benzi de tichete:")
    lines.append((churn_by_tickets * 100).round(1).to_string())
    lines.append("\nChurn pe risc:")
    lines.append((churn_by_risk * 100).round(1).to_string())
    lines.append("\n\nClienti recomandati pentru oferta (ID, cost, marja, net):")
    if selected.empty:
        lines.append("Niciun client cu NetValueOffer pozitiv sub buget.")
    else:
        cols = ["CustomerID", "RetentionOfferCost", "ExpectedMarginNext6M", "NetValueOffer"]
        lines.append(selected[cols].round(2).to_string(index=False))

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "report_summary.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    df = load_data()
    stats, freq, churn_global, churn_by = descriptive(df)
    sat_by_churn, tickets_late, churn_by_band, churn_by_tickets, corr, churn_by_plan = diagnostic(df)
    df_risk = add_risk(df)
    churn_risk = churn_by_risk(df_risk)
    high_sorted, selected = prescriptive(df_risk)
    save_charts(df_risk, churn_by_plan, churn_by_band, churn_by_tickets)
    os.makedirs(OUT_DIR, exist_ok=True)
    df_risk.to_csv(os.path.join(OUT_DIR, "clients_with_risk.csv"), index=False)
    selected.to_csv(os.path.join(OUT_DIR, "retention_recommendations.csv"), index=False)
    build_report(stats, freq, churn_global, churn_by, sat_by_churn, tickets_late, churn_by_band, churn_by_tickets, corr, churn_risk, selected)
    print("Churn global: {:.1f}%".format(churn_global * 100))
    if not selected.empty:
        print("Recomandari top 5:")
        cols = ["CustomerID", "NetValueOffer", "RetentionOfferCost", "ExpectedMarginNext6M"]
        print(selected[cols].head().to_string(index=False))


if __name__ == "__main__":
    main()
