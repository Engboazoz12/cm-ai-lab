"""Compare turnaround and deadline performance across priority groups."""

from rfi_analysis import OUTPUT, answered_requests, read_log, turnaround_by


def main():
    OUTPUT.mkdir(exist_ok=True)
    _, data = read_log()
    answered = answered_requests(data)

    # Use the recorded required date to check whether each answer was on time.
    with_due = answered.dropna(subset=["date_required"]).copy()
    with_due["answered_on_time"] = with_due["date_answered"].le(with_due["date_required"])
    on_time = with_due.groupby("priority")["answered_on_time"].agg(
        with_required_date="size", answered_on_time="sum", on_time_share="mean"
    )
    results = turnaround_by(answered, "priority").join(on_time, on="priority")
    results = results.set_index("priority").reindex(["High", "Medium", "Low"]).reset_index()
    results.to_csv(OUTPUT / "turnaround_by_priority.csv", index=False, float_format="%.6f")
    print(results.to_string(index=False))


if __name__ == "__main__":
    main()
