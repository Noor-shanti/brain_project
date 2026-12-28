# Architecture: Freelance Payment Tracker

**Status:** Implemented locally; complete visual review and exact WhatsApp acceptance cases remain outstanding.  
**Scope:** [Payment Follow-up spec](../specs/001-payment-follow-up.md).  
**Decisions:** [ADR-001: local SQLite](decisions/ADR-001-local-sqlite.md), [ADR-002: WhatsApp](decisions/ADR-002-whatsapp-follow-up.md), [ADR-003: FastAPI](decisions/ADR-003-fastapi.md), [ADR-004: follow-up wait](decisions/ADR-004-follow-up-wait.md).

## Stack

- **Interface:** Arabic right-to-left HTML and CSS, with small amounts of vanilla JavaScript where needed for interactions and confirmations.
- **Application:** Python and FastAPI, served locally with Uvicorn. Jinja templates display user data as escaped text.
- **Storage:** SQLite through Python's `sqlite3` module; the local database is a file on the user's computer (ADR-001).
- **Tests:** Python's `unittest` and FastAPI's test client for automated checks, plus the manual cases in [tests-001.md](../tests/tests-001.md). WhatsApp opening requires a suitable external environment and remains a separate manual check.

This is a single-user local application. Direct dependencies are pinned in `requirements.txt`; run and setup instructions are in [README.md](../README.md). The current local virtual environment uses system site packages; a fresh environment can install the pinned requirements.

## Parts

1. **Browser pages:** Forms and a payment list show the Arabic text from [payment-ui-ar.md](../specs/payment-ui-ar.md). The browser sends actions to the local FastAPI app.
2. **Application routes:** Receive actions, validate input and confirmations, call the business logic, and return pages or validation errors while retaining entered values. They build the user-controlled WhatsApp link; opening the link does not record a follow-up (ADR-002).
3. **Payment logic:** Apply the rules in the spec, including date-based status, the 48-hour wait, amount totals, paid/undo, and deletion. Keep this logic separate enough to test with a controlled clock.
4. **Data access:** Read and write the SQLite file using parameterized queries and transactions. The `projects` table holds client and project details; `payments` links to a project and holds payment details and its last recorded follow-up time. The status is derived from payment data and the current local date.

Code layout: `app.py` for routes, `payment_logic.py` for rules, `db.py` for data access, `templates/` for pages, and `static/` for CSS and JavaScript. `tests/test_app.py` and `tests/test_acceptance.py` contain automated checks. The local database is `data/payments.db` and is excluded from the submission archive.

## Adding or changing a feature

Review the product and decisions first. Update or propose the spec and linked acceptance tests before changing code. Then update the relevant logic, data and interface, run the tests, and update this file and project status to match the implementation.

## Verification limits

Automated results and outstanding checks are recorded in [EVIDENCE.md](../EVIDENCE.md). Remaining acceptance cases, complete visual browser inspection, exact WhatsApp acceptance cases, and final brain tests still need completion.
