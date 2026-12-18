# Developer Guidelines — BI Requirement & Meeting Hub

> Shared repo conventions (layout, testing, encoding, git) live in
> [`../DEVELOPER_GUIDE.md`](../DEVELOPER_GUIDE.md). This file is only about
> this app's schema, functions, and methodology.

## Purpose

Capture, categorize, and track user requests from dashboard review
meetings; evaluate technical feasibility; auto-generate stakeholder
follow-up notes — central workspace SQLite storage, 100% offline.

## Layout

```
bi-requirement-meeting-hub/
├── app.py                  # Streamlit UI only
├── meeting_core.py         # pure logic — no st.*
├── workspace_db.py         # shared central-DB helper — DO NOT EDIT HERE
│                           # (canonical copy lives in knowledge-snippet-vault/)
├── storage/                # legacy meetings.db (import-once, then untouched;
│                           # gitignored, never committed)
├── tests/run_tests.py      # 26 checks, no Streamlit needed
└── requirements.txt        # streamlit>=1.37 (st.dialog edit form)
```

`app.py` inserts its own directory into `sys.path`; session keys use the
`mt9_` prefix; no `st.set_page_config` (suite launcher owns it).

## Storage — central workspace DB

The `requirements` table lives in the central `<repo>/workspace/
workspace_master.db` (same columns as the legacy schema). `app.py` connects
via `workspace_db.open_workspace(<app dir>)`, which resolves the DB path
(linked-folder override → `<repo>/workspace/` → local fallback), inits the
schema, and one-time imports legacy `storage/meetings.db` rows (idempotent
per-app `migrated_*` flag in `app_meta`; the legacy file is only ever read).
`workspace/` is gitignored. Never edit `workspace_db.py` here — keep the
copies identical (canonical: `knowledge-snippet-vault/`).

## Schema (`requirements`)

`id`, `project`, `meeting_date` (ISO), `stakeholder`, `action_type`
(Change/Remove/Suggestion/To Confirm), `feasibility_status` (Pending Data
Check / Feasible (Confirmed) / Not Feasible (Blocked) / Completed),
`title`, `detail`, `technical_notes`, `created_at`, `updated_at`.

## Functions & methodology (`meeting_core.py`, all pure)

- `connect(path=None)` — default: central workspace DB via
  `workspace_db.open_workspace()` (see above); explicit `path`: standalone
  SQLite file with idempotent schema init (tests use a temp DB — never
  touches real storage). All CRUD functions take `con`.
- `add_requirement(...)` — validates enums + required fields, stamps
  created/updated.
- `update_requirement(rid, fields)` — allowlist of columns; stamps
  `updated_at`.
- `list_requirements(...)` — optional project/date/action/feasibility
  filters + LIKE search across title/detail/notes/stakeholder.
- `generate_minutes(rows, scope)` → `{markdown, email_subject, email,
  teams, counts}` grouped into: (a) Confirmed Changes & Removals
  (Change/Remove × Feasible/Completed), (b) Suggestions Under Feasibility
  Review, (c) Not Feasible with a polite technical explanation from
  `technical_notes`, (d) Open / To Confirm.
- `html_lines(text)` — escape user text + `\n` → `<br>` so detail/notes
  render with their line breaks (markdown and `st.data_editor` cells
  both collapse them).

## App-specific conventions

- Triage board: `st.data_editor` stays for quick cell triage (explicit
  Save, diffed by `id`; deletion is two-step tick + button). Below it,
  📖 Details & edit shows one expander per filtered record with detail /
  technical notes rendered via `html_lines` (line breaks preserved), and
  ✏️ Edit reopens the record in an `st.dialog` with the full Capture-style
  form (big text areas). Added 2026-12-18 after Kong's real-use feedback:
  Excel-style-only editing was inconvenient and cell display collapsed
  line breaks. Edit-dialog widget keys are per-record (`mt9_edit_<id>_*`)
  and cleared on save/cancel so reopening always shows stored values;
  the dialog validates project/title itself (`update_requirement` does
  not). Details list is paginated: latest 3 first (rows come back
  `meeting_date`/`id` DESC), ⬇️ Show 10 more reveals 10 at a time, and
  changing any filter/search resets to 3 — search still covers all
  records, pagination only limits rendering (2026-12-18).
- Minutes scopes: one meeting date or one dashboard.

## Testing

`python3 tests/run_tests.py` (temp DBs + isolated temp workspace dir, never
touches real storage) covers: CRUD, all filters + search, enum validation,
minutes grouping/counts, polite blocked-reason phrasing, all three output
formats, empty scope, `html_lines` escaping/line breaks, central-DB
delegation, legacy `meetings.db` import
(rows + ids preserved, idempotent), update round-trip on the central DB.
`AppTest` boot verified for `app.py` (0 errors; triage board editor,
details expanders and edit dialog render when rows exist).

## Future work

- Attendee list + action-owner assignment per item.
- Minutes history (regenerate past meetings).
- CSV import of backlog items.
