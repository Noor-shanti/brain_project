# ADR-004: Wait between recorded payment follow-ups

- **Date:** 2026-12-28
- **Status:** Accepted for the planned implementation
- **Decided by:** Project owner

## Context

Freelancers need to remember when they followed up without repeatedly recording payment reminders too close together. They may also need to contact clients about other matters.

## Decision

Apply the waiting rule to payment follow-up suggestions and manual follow-up records. Keep WhatsApp contact available. The waiting period and exact behavior are defined in [Spec 001, R9](../../specs/001-payment-follow-up.md).

## Why

The owner chose a waiting period to space payment follow-ups while keeping the ability to contact the client for project or payment details.

## Options rejected

- **Allow another payment follow-up record immediately:** This would not provide the chosen spacing between recorded follow-ups.
- **Disable WhatsApp during the wait:** This would also prevent convenient contact about other matters, which the owner wanted to preserve.

## Consequences

- The app must keep the last recorded follow-up time and show when a new follow-up is eligible, as specified in R9.
- The app cannot know about unrecorded messages or prevent messages sent independently in WhatsApp; see [ADR-002](ADR-002-whatsapp-follow-up.md).
- Tests must cover the waiting boundary and the availability of WhatsApp; see [test sheet 001](../../tests/tests-001.md).
