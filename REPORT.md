# Canyon View Medical Office Building RFI analysis

Source: [fictional RFI log](rfi_log.csv). Reporting date: October 30, 2026.
Analysis and code were prepared with ChatGPT/Codex. The starter files identify the original classroom workflow as Claude Code.

## Duplicate check

The full 250-row source log has zero repeated RFI IDs and zero exact duplicate rows. An exact subject match within 14 calendar days, inclusive, flagged **19 pairs involving 26 RFIs**. The check kept all source statuses and did not remove any records. [Review the flagged pairs](outputs/possible_duplicate_pairs.csv).

- **RFI-034 and RFI-035** have the same title, submitter and submission date. Their priorities and answer dates differ. Check the full questions and responses before treating either as a duplicate.
- **RFI-008 and RFI-012** came from the same submitter seven days apart. RFI-008 was answered before the second submission. That sequence is consistent with a follow-up and also warrants checking the full questions.
- **RFI-044 and RFI-047** are five days apart and share the same subject and submitter. RFI-044 is Void. The log cannot establish whether it was withdrawn or cancelled as a duplicate.

On a real project, compare the full question, drawing references, location, attachments, prior response and any linked RFI before deciding whether to consolidate entries.

## Core analysis

The input lists **250 RFIs**: 221 Closed, 17 Open and 12 Void. The core analysis excludes Void. All 221 closed RFIs have a submission date and answer date. The 29 blank answer dates are in Open or Void rows.

1. **Time to answer.** The 221 closed RFIs took **8.40 calendar days on average**. Structural had the shortest discipline average at **5.17 days** (181 total days across 35 requests). Fire Protection had the longest at **11.26 days** across 19 requests. By assignee, the Owner averaged **17.25 days** across eight requests. Group sizes vary, so review the counts alongside the averages. [Discipline table](outputs/turnaround_by_discipline.csv) · [Assignee table](outputs/turnaround_by_assignee.csv)
2. **Open and overdue.** Of 17 open RFIs, **13** had required dates before October 30, 2026. RFI-079 had the oldest required date and was **211 calendar days past due** at export. [Past-due list](outputs/past_due_open_rfis.csv)
3. **Monthly intake.** The monthly counts cover **238** non-Void requests from November 2025 through October 2026. May 2026 had the most submissions (**32**). [Monthly intake table](outputs/monthly_submissions.csv)

![Bar chart of average calendar days to answer by discipline](outputs/avg_days_by_discipline.png)

Dates are interpreted as calendar dates. Turnaround equals answer date minus submission date for closed requests. Past due means Open with a required date earlier than the export date. Monthly intake uses submission dates across the non-Void population.

### Structural verification instructions

Open the original CSV in Excel. Enter `days` in M1 and enter `=IF(I2="","",I2-B2)` in M2. Fill down through M251 and format column M as Number. In a blank cell enter `=AVERAGEIFS(M:M,C:C,"Structural",J:J,"Closed")`. This selects the 35 closed Structural RFIs and should show **5.17** to two decimals. The Python value is 181 / 35 = 5.1714285714.

### Reproduce the core outputs

```sh
python -m pip install -r requirements.txt
python rfi_analysis.py
```
