# ADR-001: Use local SQLite storage

- **Date:** 2026-12-28
- **Status:** Accepted
- **Decided by:** Project owner

## Context

The first version needs to store payment follow-up information so it remains available after the application is closed. The project owner wants a small working application for the training project.

## Decision

Use a local SQLite database for the first version. The application will run locally and store its data in a database file on the same computer.

## Why

SQLite provides a database while keeping the first version manageable. It does not require setting up a cloud database service or an account to run locally.

## Options rejected

- **Browser local storage:** Simple, but the project owner chose an actual database for this version.
- **Supabase:** Offers a hosted database, but setting up a cloud service and access controls adds work that is not needed for the local first version.

## Consequences

- A small local application server will access the SQLite file.
- The data stays on the computer and is not automatically available on other devices.
- The database file must be kept safe; losing it can mean losing its data.
- Use invented client information in development and demonstrations.
