# Global vocabulary validation — 2026-11-30
این گزارش وضعیت بانک محلی پس از داوری چهار حرف و اعتبارسنجی ماشینی را خلاصه می‌کند. فایل‌های CSV/Excel در مخزن محلی هنوز نیازمند sync/commit هستند؛ گزارش‌های حرف ث، ژ، ظ و پژوهش ذ به GitHub اضافه شده‌اند.

## Snapshot
- Total records: 4454
- selected: 3996
- status: approved=110, provisionally_accepted=3034, needs_review=1041, rejected=269
- approved-selected tiers: green=77, yellow=33, red=0
- Approved entries have non-empty definition and source URL.
- Vocabulary_Manager.xlsx rebuilt from CSV and row-by-row verified locally: 4454 data rows, 21 columns, table/validation ranges resized.
- Structural validation of approved-selected entries: 0 detected issues (category, initial-letter, assigned-level compatibility, per-letter/category caps, normalized duplicates, source metadata, Excel sync).
- Approved-only preflight: easy=32, medium=47, hard=99.

## Letter-level content review
| Letter | Selected | Approved | Reserve | Rejected | Status |
|---|---:|---:|---:|---:|---|
| ث | 42 | 41 | 0 | 8 | Complete |
| ژ | 48 | 48 | 0 | 14 | Complete |
| ظ | 20 | 20 | 2 | 6 | Complete |
| خ | 126 | 1 | 0 | 9 | Partial; خرخره only |
| ذ | 38 | 0 | 4 | 13 | Research done; CSV/Excel adjudication pending |

## Release rules
- Only status=approved and selection_status=selected are eligible for booklets.
- Green is preferred. Yellow is valid but less common/disputed and must carry the acceptance legend. Red is reserved for scarcity and is not currently approved.
- A valid but unusual word is not colored merely because it feels unusual; spelling/category validity governs.
- Category shortages trigger another internet search. If no defensible term exists, leave the cell blank rather than force an invalid answer.
- This structural report does not mean all letters have undergone full source/content review. Full review remains in progress.

## Remaining work
- Restore Desktop Commander Remote connection and sync local commits/changes to GitHub.
- Apply the letter ذ research recommendations to CSV and Excel, correct spellings, and validate.
- Continue content/source adjudication across remaining letters, search missing category entries, and synchronize both vocabulary files.
- Once the complete approved bank is stable, build final A6 PDFs and run visual/RTL/print checks.
