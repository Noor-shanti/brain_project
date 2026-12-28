# ADR-003: Use FastAPI for the local application

- **Date:** 2026-12-28
- **Status:** Accepted for the planned implementation
- **Decided by:** Project owner

## Context

The application needs a local Python web server for the payment flow. Flask was initially proposed in the architecture; before implementation, the project owner asked to use FastAPI.

## Decision

Use Python and FastAPI, served locally with Uvicorn. Use HTML templates for the Arabic interface and keep SQLite as specified in [ADR-001](ADR-001-local-sqlite.md).

## Why

The project owner selected FastAPI, and it supports the planned local application and HTML templates while keeping the agreed Python and SQLite approach.

## Options rejected

- **Flask:** The initial proposal is also suitable, but the owner chose FastAPI before any application code was written.
- **A separate frontend application and API:** This adds a separate application and build setup that is unnecessary for the first feature.

## Consequences

- The project needs FastAPI, Uvicorn and the dependencies used for templates, forms and tests in its local environment.
- The implementation and tests must follow the FastAPI architecture in [ARCHITECTURE.md](../ARCHITECTURE.md).
- This changes the planned framework only; payment rules, local SQLite and user-controlled WhatsApp follow-up remain unchanged.
