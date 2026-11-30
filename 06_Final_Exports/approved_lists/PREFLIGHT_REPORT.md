# Approved vocabulary production preflight
Bank rows: 4445
Eligible answer records by level: easy=4, medium=5, hard=6
Eligibility requires status=approved, selection_status=selected, nonempty term/letter/category/definition/source_url, and level assignment.
No record status is changed by this script.

Exclusion counters (evaluated across bank rows/levels):
- missing_definition: 875
- not_approved: 4423
- not_selected: 460

Generated CSVs:
- approved_lists/easy_approved_answers.csv
- approved_lists/medium_approved_answers.csv
- approved_lists/hard_approved_answers.csv

Release gate: do not generate or publish final answer booklets until eligible counts are sufficient and the output has been reviewed.
