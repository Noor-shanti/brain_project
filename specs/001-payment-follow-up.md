# Spec 001: Payment Follow-up

**Status:** Implemented; acceptance verification is incomplete.  
**Date:** 2026-12-28  
**Decisions:** ADR-001, ADR-002, ADR-004.  
**References:** [Product](../docs/PRODUCT.md), [local SQLite decision](../docs/decisions/ADR-001-local-sqlite.md), [WhatsApp decision](../docs/decisions/ADR-002-whatsapp-follow-up.md), [follow-up wait decision](../docs/decisions/ADR-004-follow-up-wait.md), [Arabic interface text](payment-ui-ar.md).

## Problem and North Star

Freelancers forget payment dates, records, or follow-ups. Show every payment in one local list; see the [North Star](../docs/PRODUCT.md).

## User stories

- As a freelancer, I can record an agreed project and its payments and see what needs attention.
- I can open a prepared WhatsApp message, decide whether to send it, and separately record a follow-up.
- I can mark a payment paid and correct or remove records when needed.

Example with invented data: client `Ahmad`, project `Website`, WhatsApp number `+970 599 123 456`, project price `1000`, payment `300` shekels, and due date `2027-01-05`.

## Business rules

**R1 - Project:** Save client and project names, WhatsApp number, project price, and at least one payment with amount and due date, locally in SQLite (ADR-001).

**R2 - Payments:** A project can have multiple payments added over time. Each has its own amount, due date, paid status, optional actual payment date, and last follow-up time.

**R3 - Amounts:** Price and payment amounts are whole shekels from 1 to 999,999,999; reject fractions without rounding. Payment totals must not exceed project price, including after edits.

**R4 - Project edits:** Client and project details are editable. A price change requires confirmation; cancel keeps the saved price. Existing payments do not change. A separately agreed project can be recorded separately.

**R5 - Payment edits:** An unpaid payment's amount and due date are editable. An amount change requires confirmation; cancel keeps the payment unchanged. A paid payment's amount and due date are locked until undo (R10).

**R6 - Partial receipts:** A payment is unpaid or paid in full. The user can manually split an unpaid payment into paid and unpaid records. Use the original due date for the remainder if no new date was agreed; it can be edited later. Do not claim the split is complete until both records are saved.

**R7 - Status:** Using the device's local date, an unpaid payment is pending if its due date is future, due today if today, or overdue if past. Paid overrides these statuses and needs no follow-up.

**R8 - Suggestion:** Suggest follow-up for unpaid payments due today or overdue unless R9 applies. Show suggestions inside the app; no automatic notifications or background messages.

**R9 - Follow-up record (ADR-004):** After sending, the user can record a follow-up for an unpaid payment at the device's current time. For 48 elapsed hours, warn and prevent another record or suggestion; WhatsApp stays available. Due-date edits do not erase the time or reset the wait. No backdating or undo. An incorrect device clock affects the calculation.

**R10 - Paid and undo:** A payment may be entered or marked paid without confirmation. The actual payment date is optional, never assumed, and if provided must be real and no later than today. Undo requires confirmation; cancel changes nothing. Confirm returns it to unpaid, clears the actual date, and preserves the follow-up time and remaining wait.

**R11 - Deletion:** Deleting an unpaid payment requires confirmation; cancel changes nothing. Delete that payment and its follow-up data only. Keep the project accessible for adding payments even when its last payment is deleted. A paid payment must first be undone; undo and delete require separate confirmations.

**R12 - WhatsApp:** Open the client's international number with the populated [Arabic template](payment-ui-ar.md) (ADR-002), preserving Arabic, spaces and emoji. The user may edit or erase it and decides whether to send. Opening WhatsApp does not record or prove a follow-up. Contact remains available for paid payments and during the wait, without a separate contact action.

**R13 - Validation:** Trim names; each must have 1 to 100 characters. The due date must be real. Accept Arabic or Western digits, spaces, hyphens and an optional leading `+` in the WhatsApp number. Normalize to Western digits without formatting: 8 to 15 digits, no leading zero. Do not guess a country code or remove a domestic zero; formatting cannot prove the number or WhatsApp availability. For invalid input, show the relevant error, retain entered values and do not save.

**R14 - Privacy:** Use fictional client data in development and the demo; keep real client data and secrets out of submitted sample files and the brain.

**R15 - Display:** The interface is Arabic and right-to-left; names may use Arabic or other languages. Display user input as text, not executable HTML. See [Arabic text](payment-ui-ar.md) for the template and proposed copy.

## Acceptance criteria

- **AC1 (R1, R2):** Given valid project details and a payment, when saved, then the payment appears with its project, amount, due date, and status; another valid payment can be added separately.
- **AC2 (R3):** Given a project price of 1,000 and payments totaling 800, when adding 201 or reducing the price to 799, then the invalid change is rejected; adding 200 is allowed.
- **AC3 (R12, ADR-002):** Given a saved payment and client number, when WhatsApp is opened, then the conversation contains the populated template with Arabic, spaces, and emoji preserved, and opening it does not record a follow-up.
- **AC4 (R7, R8):** Given an unpaid payment, when its due date is future, today, or past, then its status is respectively pending, due today, or overdue; today and past are suggested for follow-up unless R9 applies.
- **AC5 (R9, R12):** Given a follow-up recorded less than 48 hours ago, when another is attempted, then it is rejected, the previous time remains, a warning appears, and WhatsApp remains available.
- **AC6 (R9):** Given a follow-up recorded Monday at 15:00 for an unpaid payment due or overdue, when it is Wednesday at 15:00, then a new follow-up is eligible. Changing the due date does not erase its time or reset the wait.
- **AC7 (R10):** Given a payment marked paid without an actual date, when saved, then it is paid without an inferred date or follow-up suggestion; a future actual date is rejected.
- **AC8 (R9, R10):** Given a paid payment with an actual date and a recorded follow-up, when undo is cancelled, then nothing changes; when confirmed, it becomes unpaid, the actual date is cleared, and the follow-up time and remaining wait are preserved.
- **AC9 (R11):** Given an unpaid payment, when deletion is cancelled, then it remains; when confirmed, only that payment and its follow-up information are removed. A paid payment must first be separately undone.
- **AC10 (R4):** Given a valid project price change, when the user cancels confirmation, then the price remains unchanged; when confirmed, it changes without changing existing payments.
- **AC11 (R5):** Given a valid unpaid payment amount change, when confirmation is cancelled, then it remains unchanged; when confirmed, it is saved. A paid payment's amount and due date cannot be edited directly.
- **AC12 (R6):** Given an unpaid payment of 500, when it is manually changed to 300, marked paid, and an unpaid 200 is added with the original due date, then both records appear separately and total 500.
- **AC13 (R13):** Given an empty or over-100-character trimmed client or project name, when saved, then the change is rejected with the relevant error and the entered values remain available.
- **AC14 (R3, R13):** Given an amount that is zero, negative, fractional, or above 999,999,999, when saved, then it is rejected without rounding; a valid whole amount within the limit is accepted if R3 is satisfied.
- **AC15 (R12, R13):** Given the fictional number `+970 599 123 456` in Western or Arabic digits, when saved and WhatsApp is opened, then the link uses `970599123456`.
- **AC16 (R13):** Given a WhatsApp number with letters, a normalized leading zero, or fewer than 8 or more than 15 digits, when saved, then it is rejected without claiming the number's availability was checked.
- **AC17 (R9, R10, R12):** Given a paid payment, when viewed, then recording a payment follow-up is unavailable while WhatsApp contact remains available.
- **AC18 (R1, R9, ADR-001):** Given saved payment details and a recorded follow-up, when the application is restarted, then they remain available.
- **AC19 (R4, R12):** Given an incorrect client name or number, when corrected and saved, then subsequent displays and contact actions use the corrected details.
- **AC20 (R15):** Given valid Arabic client and project names, including the literal text `<b>Hi</b>` in one name, when the payment is saved and displayed, then the names and literal markup appear as text, and interface labels, actions, and messages are Arabic and right-to-left.
- **AC21 (R10, R13):** Given a missing or invalid due date, an invalid actual payment date, or a future actual payment date, when the user saves, then the invalid change is rejected, the relevant error is shown, and entered values remain available.
- **AC22 (R2, R11):** Given a project whose last unpaid payment was deleted, when the freelancer views the list, then the project remains available and another payment can be added to it.

## Out of scope

Automatic WhatsApp messages, push notifications, background messages, automatic partial-receipt tracking, accounts, cloud sync, invoicing, comprehensive project management, multiple currencies, and backdating or undoing follow-up records. The app cannot detect an unrecorded message.

## Review and evidence

The WhatsApp template was provided by the owner; other Arabic messages are proposed. For actual verification results and outstanding checks, see [EVIDENCE.md](../EVIDENCE.md).
