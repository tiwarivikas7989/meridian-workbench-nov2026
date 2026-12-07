# from datetime import date


# def read_promised(raw: str) -> date:
#     return date.fromisoformat(raw)

# def check_row(row: dict[str, str]) -> str:
#     try:
#         promised = read_promised(row["promised_date"])
#     except ValueError:
#         return "quarantined: promised_date is not a date"
#     else:
#         return f"accepted, due {promised.isoformat()}"
#     finally:
#         print(f"checked {row['case_id']}")


# print(check_row({"case_id": "C-3003", "promised_date": "07/03/2025"}))
# print(check_row({"case_id": "C-3001", "promised_date": "2025-03-07"}))

# ## 2025-03-07
# ## 7th march OR 3rd july


# from pathlib import Path
# from meridian_workbench.loaders import load_cases

 
# rows, ledger = load_cases('/Users/apple/workspace/meridian-workbench/fixtures/cases_failures.csv')
# print('input rows:', ledger.input_rows)
# print('accepted:', ledger.accepted)
# print('quarantined:', len(ledger.rejected))
# for r in ledger.rejected:
#     print(r.row_number, r.category, r.reason)