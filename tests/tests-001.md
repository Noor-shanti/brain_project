# Test sheet 001: Payment Follow-up

**Status:** Selected cases were run automatically; visual or external cases remain unverified. See [EVIDENCE.md](../EVIDENCE.md).  
**References:** [Spec 001](../specs/001-payment-follow-up.md), [Arabic interface text](../specs/payment-ui-ar.md).

## Fixture and method

Use a fresh local database for each test and invented data only. Unless a row says otherwise, set the device/test clock to **2027-01-05 12:00 local time** and create project P: client `Ahmad`, project `Website`, WhatsApp `+970 599 123 456`, price `1000`, with one unpaid payment A of `300` due `2027-01-05`. Times in the table are local. For boundary tests, control the test clock without waiting in real time. Run each semicolon-separated input as a separate case from a fresh fixture.

`Not run` means no actual result or pass/fail is claimed. For WhatsApp tests, inspect the generated link and decoded text; check opening the conversation only in an environment where WhatsApp is available. Never send the fictional test message. If the external check cannot be performed, record it as **Not sure**, not Pass.

| ID | AC | Exact input / action | Expected result | Actual | Pass/fail |
| --- | --- | --- | --- | --- | --- |
| T01 | AC1 | Create fixture P and A; add unpaid payment B, `200`, due `2027-02-05`. | Both payments appear separately with project, amount, due date and status. | Automated case passed | Pass |
| T02 | AC2 | P price `1000`, payments `300` and `500`; add `201`; then test `200` from a fresh fixture. | `201` is rejected; `200` is accepted and total is `1000`. | Automated case passed | Pass |
| T03 | AC2 | P price `1000`, payments `300` and `500`; change price to `799`. | Change is rejected; price and payments stay unchanged. | Automated case passed | Pass |
| T04 | AC3 | Open WhatsApp for fixture A. | Link targets `970599123456` and contains the populated Arabic template, `300`, date `5/1/2027`, spaces and emoji; no follow-up is recorded. | Exact generated link and template verified; owner reported WhatsApp worked with another fixture | Not sure |
| T05 | AC4 | Set A due date to `2027-01-06`; `2027-01-05`; `2027-01-04`. | Respectively pending, due today, overdue. Due today and overdue suggest follow-up when no wait applies. | Automated case passed | Pass |
| T06 | AC5 | A last recorded follow-up `2027-01-03 15:00`; clock `2027-01-05 14:59:59`; attempt another. | Warn; reject recording; original time remains and WhatsApp is available. | Automated case passed | Pass |
| T07 | AC6 | A last follow-up `2027-01-03 15:00`; clock `2027-01-05 15:00`; A is due today. | The 48-hour wait is over; a new follow-up is eligible. | Automated case passed | Pass |
| T08 | AC6 | A last follow-up `2027-01-04 15:00`; change due date from `2027-01-05` to `2027-01-06`. | Last follow-up time is unchanged; wait is neither restarted nor erased. | Automated case passed | Pass |
| T09 | AC7 | Create A as paid with the actual payment date blank. | Saved as paid with no assumed actual date or follow-up suggestion; no paid confirmation. | Paid-at-entry and blank date verified via test client; browser confirmation behavior not checked | Not sure |
| T10 | AC7 | Mark A paid with actual payment date `2027-01-06`. | Reject the future date; do not save the invalid change. | Automated case passed | Pass |
| T11 | AC8 | A paid, actual date `2027-01-04`, last follow-up `2027-01-04 15:00`; start undo and cancel. | Paid status, actual date and follow-up time remain unchanged. | Owner reported cancel kept payment paid; exact test data and browser state not checked | Not sure |
| T12 | AC8 | Same state as T11; confirm undo. | A is unpaid, actual date cleared, follow-up time preserved and its 48-hour wait still applies. | Automated case passed | Pass |
| T13 | AC9 | P has unpaid A and unpaid B `200`; delete A and cancel. | A, B and their data remain unchanged. | Server rejects unconfirmed delete; browser cancellation not checked | Not sure |
| T14 | AC9 | P has unpaid A with last follow-up `2027-01-04 15:00` and unpaid B `200`; delete A and confirm. | A and its follow-up data are removed; B remains. | Automated case passed | Pass |
| T15 | AC9 | Mark A paid; attempt direct delete; then confirm undo and separately confirm delete. | Direct delete is unavailable; two separate confirmations are required to undo and delete. | Paid delete lock and separate confirmed server actions tested; browser dialogs not checked | Not sure |
| T16 | AC10 | Change P price `1000` to `1200` and cancel; repeat from fresh fixture and confirm. | Cancel keeps `1000`; confirm saves `1200`; A's amount and due date remain unchanged. | Price confirmation guard tested; browser cancellation not checked | Not sure |
| T17 | AC11 | Change unpaid A amount `300` to `400` and cancel; repeat from fresh fixture and confirm. | Cancel keeps `300`; confirm saves `400`. | Amount confirmation guard tested; browser cancellation not checked | Not sure |
| T18 | AC11 | Mark A paid; attempt to change amount to `400` and due date to `2027-01-06`. | Neither edit is saved while A is paid. | Automated case passed | Pass |
| T19 | AC12 | Start with unpaid A `500` due `2027-01-05`; change to `300`, mark paid, add unpaid `200` with the original due date. | Two separate records total `500`; remainder is unpaid and due `2027-01-05`. | Automated case passed | Pass |
| T20 | AC13 | **Nasty:** set client name to three spaces; separately set project name to `A` repeated 101 times. | Reject each with its name error; retain entered values. | Automated case passed | Pass |
| T21 | AC14 | **Nasty:** enter project price `0`, `-1`, `100.5`, and `1000000000`, separately; repeat for payment amount. | Each invalid amount is rejected without rounding. | Automated case passed | Pass |
| T22 | AC14 | Set price to `999999999` with A `300`; separately use price and payment amount both `999999999`. | Both valid whole-number cases save when the total rule is met. | Automated case passed | Pass |
| T23 | AC15 | Enter `+970 599 123 456`; separately enter `+٩٧٠ ٥٩٩ ١٢٣ ٤٥٦`; open WhatsApp. | Both normalize to link number `970599123456`. | Normalized links verified; external WhatsApp opening not checked | Not sure |
| T24 | AC16 | **Nasty:** enter `+97059x123456`, `0599123456`, `1234567`, and `1234567890123456`, separately. | Reject each with the number error; do not claim WhatsApp availability was checked. | Automated case passed | Pass |
| T25 | AC17 | Mark A paid; view its follow-up and contact actions. | Payment follow-up recording is unavailable; WhatsApp remains available. | Automated case passed | Pass |
| T26 | AC18 | Save P and A; record follow-up at `2027-01-05 12:00`; close and restart application. | P, A, and the exact follow-up time remain available. | Data and follow-up survived an ASGI lifecycle restart; full server-process restart not checked | Not sure |
| T27 | AC19 | Change client name to `Lina` and number to `+970 599 654 321`; save and open contact. | Displays use `Lina`; WhatsApp link uses `970599654321`. | Automated case passed | Pass |
| T28 | AC20 | **Nasty:** client name `أحمد <b>Hi</b>`, project `الموقع`; save and view. | Names and literal `<b>Hi</b>` appear as text, not HTML; interface is Arabic and right-to-left. | HTML RTL and escaping verified; visual layout not checked | Not sure |
| T29 | AC21 | **Nasty:** due date blank; due date `2027-02-30`; actual paid date `2027-02-30`; actual paid date `2027-01-06`, separately. | Reject each with relevant date error; retain entered values and do not save invalid change. | Server rejection and returned HTML values verified; browser field behavior not checked | Not sure |
| T30 | AC3 | Open WhatsApp for A and do not send; return to the application. | The application has no recorded follow-up merely from opening WhatsApp. | Link generation did not record a follow-up in automated test; exact external trial not independently observed | Not sure |
| T31 | AC1 | Create P with A due `2027-01-05`; close and reopen its list. | A appears with P, `300`, its due date and due-today status. | List returned correctly on repeated requests; browser reopen not checked | Not sure |
| T32 | AC8 | A is paid with blank actual date and last follow-up `2027-01-02 15:00`; confirm undo. | A becomes unpaid, date remains blank and previous follow-up time remains; the elapsed wait is not restarted. | Automated case passed | Pass |
| T33 | AC22 | Delete fixture A after confirmation, then view P and add unpaid payment `200` due `2027-02-05`. | P remains visible with an add-payment action; the new payment belongs to P. | Automated case passed | Pass |

## Trace and results

Every AC from AC1 through AC22 has at least one linked test above. Several tests contain multiple independent cases; run and record every case before reporting that test as passing. A Pass marked automated reflects the checks in `test_acceptance.py`; cases needing browser or external verification remain Not sure or Not run. See [EVIDENCE.md](../EVIDENCE.md) for actual results and brain-quality checks.
