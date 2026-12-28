# Product: Freelance Payment Tracker

## Problem

Freelancers can forget payment due dates, forget to record payments, or lose track of when to follow up with clients.

## Users

Freelancers in any field who need to follow up on client payments.

## North Star

Every recorded payment appears in one list with its amount, due date, status, and a button that opens the client's WhatsApp conversation.

## First feature

After agreeing with a client on a project, its price, and the first payment date, a freelancer can record the client, project, and payment details. A project can have multiple payments, including payments added later. The freelancer can see each payment's status, open WhatsApp with a prepared follow-up message, record a follow-up after sending it, and mark a payment as paid when it has been paid in full. The freelancer can edit the WhatsApp message and chooses whether to send it.

## Glossary

| Term | Meaning |
| --- | --- |
| Freelancer | The person using the tracker to follow up on payments. |
| Client | The person the freelancer follows up with about a payment. |
| Project price | The agreed total price of a client's project. |
| Payment | An agreed payment for a freelancer's project; a project can have more than one. |
| Due date | The date recorded as the payment's due date. |
| Payment status | A label describing where a payment stands; see [Spec 001](../specs/001-payment-follow-up.md) for the rules. |
| Follow-up message | A prepared message about a payment that opens in WhatsApp for the freelancer to review. |

## Not our goal for the first version

- Sending messages automatically on the freelancer's behalf.
- Building a full email or WhatsApp messaging integration.
- Recording partial receipts against a single payment automatically: this is a possible future improvement, not part of the first version. See [Spec 001](../specs/001-payment-follow-up.md) for the manual approach.
