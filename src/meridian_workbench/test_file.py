from pathlib import Path
from meridian_workbench.loaders import load_cases

 
rows, ledger = load_cases(Path('fixtures/cases_failure.csv'))
print('input rows:', ledger.input_rows)
print('accepted:', ledger.accepted)
print('quarantined:', len(ledger.rejected))
for r in ledger.rejected:
    print(r.row_number, r.category, r.reason)