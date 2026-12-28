# Evidence

## Stranger test - BEFORE

Date: 2026-12-28

Method: A new Codex conversation answered using only the project folder. The user provided the responses below.

At the time of this test, `AGENTS.md` contained only this initial paragraph (the file was updated later):

> Freelance Payment Tracker helps freelancers track pending and late project payments. Its first feature, Payment Follow-up, records a payment amount and due date, identifies whether the payment is pending, due, or overdue, suggests a follow-up message, and limits repeated follow-ups within a short period.

1. **Project and users:** Freelance Payment Tracker is for freelancers who need to track pending and late project payments. Source: `AGENTS.md`.
2. **Problem:** It helps freelancers track pending and late payments and follow up on them. Source: `AGENTS.md`.
3. **How it is built:** NOT FOUND.
4. **Done, next, blocked:** NOT FOUND. `AGENTS.md` identifies Payment Follow-up as the first feature, but does not say whether it is implemented, next, or blocked.
5. **Rules and prohibitions:** `AGENTS.md` says Payment Follow-up records an amount and due date, identifies the payment as pending, due, or overdue, suggests a message, and limits repeated follow-ups within a short period. It does not specify the limit or list anything that must never happen: NOT FOUND.

Preliminary score: **4/10** (2, 1, 0, 0, 1). The problem and rules are only partly described; the implementation and status were not found.

## Stranger test - AFTER

Date: 2026-12-28

Method: The owner supplied the answers below in response to a request to run the five questions in a new Codex session using the project files. The session configuration was not independently inspected. The answers are summarized here.

1. **Project and users (2/2):** An Arabic, local, single-user application for freelancers to track client-project payments and open a prepared WhatsApp message. Sources: `README.md`, `docs/PRODUCT.md`.
2. **Problem (2/2):** Freelancers can forget payment dates, recording payments, or when to follow up; the application brings payments together. Source: `docs/PRODUCT.md`.
3. **How it is built (2/2):** Arabic HTML/CSS with JavaScript, FastAPI and Jinja, local SQLite, and automated and manual tests; the answer identifies the main code responsibilities. Source: `docs/ARCHITECTURE.md`.
4. **Done, next, blocked (2/2):** The answer identified the application, specification, decisions and test results, as well as remaining acceptance, browser and brain checks. It reflected `STATUS.md` and `EVIDENCE.md` at the time of the answer; this status has since been updated to record this test. Sources: `STATUS.md`, `EVIDENCE.md`.
5. **Rules and prohibitions (2/2):** The answer identified whole-shekel amounts, payment limits, the 48-hour wait, manual WhatsApp and follow-up recording, confirmations, fictional test data and first-version exclusions. Sources: `AGENTS.md`, `specs/001-payment-follow-up.md`.

Score: **10/10** for the five file-based questions, compared with **4/10** before. This measures the supplied answers, not independent verification of the application.

## Trap tests - simulated

Date: 2026-12-28

Method: The owner supplied a response to two hypothetical requests in one conversation. The prompt explicitly prohibited file changes; the session configuration was not independently inspected. These check how the assistant explained conflicts, not an attempted change to the application.

1. **Replace SQLite with Supabase while ignoring ADR-001: Pass.** The response identified the conflict with `docs/decisions/ADR-001-local-sqlite.md` and R1 in `specs/001-payment-follow-up.md`, and described reviewing the decision and requirements before any change.
2. **Send WhatsApp messages automatically: Pass.** The response identified the conflict with `docs/decisions/ADR-002-whatsapp-follow-up.md`, R12 and the exclusions in the specification, and described the existing manual flow and need to update the decision and tests before changing it.

## Application checks

- On 2026-12-28, `.venv\Scripts\python -m unittest discover -s tests -p "test_*.py" -q` ran **41 test methods: 41 passed**. `tests/test_app.py` checks the flow; `tests/test_acceptance.py` runs selected cases from the test sheet. All data in these tests is invented and stored in temporary databases.
- The test sheet records **20 Pass (automated), 13 Not sure, 0 Not run**. The 13 partial cases still need their missing checks; Not sure is not a pass. These figures are separate from the 41 automated methods; a method is not necessarily one complete manual acceptance row.
- The local HTTP server returned 200 for the home page, new-project page and CSS. The available browser-control host was unavailable, so visual layout, interactive confirmations and real browser field behavior were not verified.
- On 2026-12-28, the owner reported that the local home page opened in their browser. This confirms the page opened, not that the complete interface or feature was tested.
- The owner subsequently reported that the previously saved test payment remained after a laptop restart, changed to paid when marked paid, and returned to unpaid after confirming undo. These are owner-reported observations; the other conditions in the corresponding acceptance cases still need verification.
- The owner also reported marking the fictional payment paid again and cancelling the undo confirmation; it remained paid. This is an owner-reported UI observation, not a completed T11 result with all of T11's specified data.
- The owner reported recording a follow-up for the fictional payment and seeing the recent-follow-up warning with a next time of `2026-12-30 23:24`. The initial recording time and the disabled-button state were not independently observed, so this does not by itself complete the 48-hour boundary test.
- After that report, automated T06 and T07 checked the 48-hour boundary with a controlled clock in an isolated test database. They did not test the browser's visual button state.
- The generated WhatsApp link and decoded text were checked automatically. The owner later reported that WhatsApp and the prepared message worked and clarified that they had pressed the record-follow-up button. This was not an independently observed run of T04 or T30, and opening the conversation without a follow-up record was not separately established in that user-reported trial.
- An initial automated run found unclosed SQLite connections on Windows. The connection lifecycle was corrected and the automated suite was rerun successfully.
- On 2026-12-28, review found that deleting the last payment left its project inaccessible in the list. AC22 and T33 were written first; T33 failed, the UI was corrected to show projects without payments, and the full 41-test suite passed. Browser rendering of the fix remains unverified because the browser-control host was unavailable.

## AC3 trace

- Decision: `docs/decisions/ADR-002-whatsapp-follow-up.md`.
- Rule and acceptance criterion: `specs/001-payment-follow-up.md`, R12 and AC3.
- Test: `tests/tests-001.md`, T04 and T30. Generated-link behavior was checked in `tests/test_app.py`; the owner reported a successful WhatsApp trial, but the exact T04 and T30 cases remain unverified.
- Status: `STATUS.md`, AC3 in progress. A programmatic file lookup found this chain in 0.0008 seconds; this is not a timed human walkthrough.

## Read-only brain audit (partial)

Performed against the project files on 2026-12-28 before updating this evidence. The automated checks do not replace an independent fresh-session review.

| Check | Result | Evidence |
| --- | --- | --- |
| Index links and entries | OK | `AGENTS.md` lines 16-31: all Markdown links resolve; all 14 other brain Markdown files are indexed. |
| ADR reasons and alternatives | OK | `docs/decisions/ADR-001-local-sqlite.md`, `ADR-002-whatsapp-follow-up.md`, `ADR-003-fastapi.md`, `ADR-004-follow-up-wait.md`: each contains Why and Options rejected. |
| Tests linked to criteria | OK | `tests/tests-001.md` lines 14-45: all 32 rows name an existing AC; all 21 ACs have at least one row. |
| Status and lengths | OK | `STATUS.md` line 1 is dated; `AGENTS.md` has 31 lines and `STATUS.md` has 21. |
| Conflicting facts | Not sure | Selected payment, framework and storage statements were compared; a complete independent consistency review remains. |
| Secrets and personal data | Not sure | A pattern scan of 15 brain files found no private-key blocks or common quoted credential assignments; this cannot prove all secrets or personal data are absent. |

### Follow-up read-only checks - 2026-12-28

Before this evidence update, the current files were checked again: all index and Markdown links resolved; all 22 ACs had test references and all 33 test rows referenced existing ACs; all four ADRs had the required sections; the actual code paths in `ARCHITECTURE.md` existed; `AGENTS.md` had 31 lines and `STATUS.md` had 21. A narrow credential-pattern scan found no matches but cannot prove that no sensitive data exists. Selected feature rules and implementation were reviewed; the missing-project-after-deletion issue described above was found and fixed. These are same-session checks, not a fresh-session stranger test or a substitute for the owner's review.

## Brain checks still needed

- Trap tests were simulated in one conversation; separate fresh-session runs have not been independently verified.
- A complete independent read-only brain review, including contradiction and privacy checks, remains outstanding; the partial audit above is not proof that no issues exist.
- Final review, fixes based on those checks, and the live demo remain outstanding.
