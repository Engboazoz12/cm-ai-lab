"""Reproduce the duplicate check and core analysis for the CM AI Lab."""

from itertools import combinations
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "outputs"
AS_OF = pd.Timestamp("2026-10-30")  # Export date in the starter README.
DATE_COLUMNS = ["date_submitted", "date_required", "date_answered"]
PAIR_COLUMNS = [
    "subject", "rfi_id_1", "submitted_1", "submitted_by_1", "status_1",
    "rfi_id_2", "submitted_2", "submitted_by_2", "status_2", "days_apart",
]


def read_log():
    """Preserve source text for the exact row check and parse dates separately."""
    raw = pd.read_csv(ROOT / "rfi_log.csv", dtype=str, keep_default_na=False)
    data = raw.copy()
    for column in DATE_COLUMNS:
        data[column] = pd.to_datetime(
            raw[column].replace("", None), format="%Y-%m-%d", errors="raise"
        )
    return raw, data


def find_duplicates(raw, data):
    """Check IDs, full source rows, and unordered pairs with identical subjects."""
    repeated_ids = raw.loc[raw["rfi_id"].duplicated(keep=False)].sort_values("rfi_id")
    repeated_rows = raw.loc[raw.duplicated(keep=False)]
    pairs = []
    candidates = data.loc[data["subject"].ne("")].dropna(subset=["date_submitted"])
    for subject, group in candidates.groupby("subject"):
        ordered = group.sort_values(["date_submitted", "rfi_id"])
        for first, second in combinations(ordered.itertuples(index=False), 2):
            days_apart = (second.date_submitted - first.date_submitted).days
            if days_apart <= 14:
                pairs.append((
                    subject, first.rfi_id, first.date_submitted, first.submitted_by, first.status,
                    second.rfi_id, second.date_submitted, second.submitted_by, second.status,
                    days_apart,
                ))
    return repeated_ids, repeated_rows, pd.DataFrame(pairs, columns=PAIR_COLUMNS)


def answered_requests(data):
    """Calculate elapsed calendar days for closed RFIs with both dates."""
    answered = data.loc[data["status"].eq("Closed")].dropna(
        subset=["date_answered", "date_submitted"]
    ).copy()
    answered["days_to_answer"] = (answered["date_answered"] - answered["date_submitted"]).dt.days
    if answered["days_to_answer"].lt(0).any():
        raise ValueError("A closed RFI has an answer date earlier than its submission date.")
    return answered


def turnaround_by(answered, column):
    """Keep the group size and total days beside the average for verification."""
    return answered.groupby(column)["days_to_answer"].agg(
        answered_count="size", total_days="sum", average_days="mean"
    ).reset_index()


def save_chart(by_discipline):
    chart = by_discipline.sort_values("average_days")
    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    bars = ax.barh(chart["discipline"], chart["average_days"], color="#8C1D40")
    ax.bar_label(bars, fmt="%.2f", padding=5)
    ax.set_xlim(0, max(chart["average_days"]) * 1.16)
    ax.set_xlabel("Average calendar days to answer")
    ax.set_title("RFI response time by discipline", loc="left", weight="bold")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    fig.savefig(OUTPUT / "avg_days_by_discipline.png", dpi=180)
    plt.close(fig)


def main():
    OUTPUT.mkdir(exist_ok=True)
    raw, data = read_log()
    repeated_ids, repeated_rows, pairs = find_duplicates(raw, data)
    active = data.loc[data["status"].ne("Void")].copy()
    answered = answered_requests(active)

    # An open RFI becomes overdue after its required date has passed.
    overdue = active.loc[active["status"].eq("Open") & active["date_required"].lt(AS_OF)].copy()
    overdue["days_past_due"] = (AS_OF - overdue["date_required"]).dt.days
    overdue = overdue.sort_values(["date_required", "rfi_id"])
    monthly = (
        active.groupby(active["date_submitted"].dt.strftime("%Y-%m"))
        .size().rename("rfi_count").rename_axis("submission_month").reset_index()
    )
    by_discipline = turnaround_by(answered, "discipline")
    by_assignee = turnaround_by(answered, "assigned_to")

    tables = {
        "repeated_rfi_ids": repeated_ids,
        "exact_duplicate_rows": repeated_rows,
        "possible_duplicate_pairs": pairs,
        "turnaround_by_discipline": by_discipline,
        "turnaround_by_assignee": by_assignee,
        "past_due_open_rfis": overdue,
        "monthly_submissions": monthly,
    }
    for name, table in tables.items():
        table.to_csv(OUTPUT / f"{name}.csv", index=False, date_format="%Y-%m-%d",
                     float_format="%.6f")
    save_chart(by_discipline)

    rank = by_discipline.sort_values("average_days")
    print("Source status counts:", data["status"].value_counts().to_dict())
    print("Missing dates:", data[DATE_COLUMNS].isna().sum().to_dict())
    print("Closed rows without both dates:", int(active["status"].eq("Closed").sum()) - len(answered))
    print("Repeated IDs:", repeated_ids["rfi_id"].nunique())
    print("Exact duplicate rows:", len(repeated_rows))
    print("Potential duplicate pairs:", len(pairs))
    print(f"Average response time: {answered['days_to_answer'].mean():.2f} calendar days")
    print(f"Structural average: {rank.loc[rank['discipline'].eq('Structural'), 'average_days'].iloc[0]:.2f}")
    print(f"Past due as of {AS_OF.date()}: {len(overdue)}")
    print(f"Monthly total, excluding Void: {monthly['rfi_count'].sum()}")


if __name__ == "__main__":
    main()
