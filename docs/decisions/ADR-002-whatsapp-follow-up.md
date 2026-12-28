# ADR-002: Use WhatsApp for user-controlled follow-up

- **Date:** 2026-12-28
- **Status:** Accepted
- **Decided by:** Project owner

## Context

The freelancer needs a convenient way to contact a client about a payment. The freelancer may also need to contact the client about other project or payment details.

## Decision

The application prepares a follow-up message and opens the client's WhatsApp conversation. The freelancer reviews and sends the message in WhatsApp and manually records a follow-up after sending it. The WhatsApp contact remains available for other communication, including during the waiting period between follow-ups.

## Why

This lets the freelancer contact the client directly while remaining in control of what is sent. Keeping contact available also supports conversations about other project or payment details.

## Options rejected

- **Copy the message manually:** The project owner preferred a button that opens WhatsApp with the message ready.
- **Send automatically:** The project owner chose to review and send the message personally.

## Consequences

- The application needs the client's WhatsApp number, including the country code.
- Opening WhatsApp does not prove that a message was sent; follow-up is recorded by the freelancer.
- A warning cannot prevent messages sent independently through WhatsApp; the freelancer makes the final choice.
