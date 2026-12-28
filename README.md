# Freelance Payment Tracker

Local, single-user Arabic payment follow-up application. The feature rules and limitations are in [Spec 001](specs/001-payment-follow-up.md). The project brain index is [AGENTS.md](AGENTS.md).

## Run on Windows

Open a terminal in this folder with Python installed, then run:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn app:app --host 127.0.0.1 --port 8765
```

Open `http://127.0.0.1:8765` on the same computer. Stop the server with Ctrl+C. The SQLite database is created in `data/payments.db`; keep it if you want to retain your records. It is excluded from the submission archive and is not backed up or synced automatically.

## Run automated checks

```powershell
.\.venv\Scripts\python -m unittest discover -s tests -p "test_*.py" -v
```

The separate [test sheet](tests/tests-001.md) records manual acceptance cases and their status. The app opens a prepared WhatsApp link; the user decides whether to send and manually records a payment follow-up. It does not send messages or notifications automatically.
