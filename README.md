# CCD HealthLink Routing

Usable MVP for routing HealthLink360 grocery lists into CCD fulfillment operations.

## What is implemented

- FastAPI backend with ingest, validate, transform, and export stages
- Configurable rules engine with default allergy, cutoff, quantity, and dietary rules
- JSON and CSV export endpoints for vendor feeds, pick lists, and delivery manifests
- Mock order generator and manual status transition workflow
- Lightweight operator dashboard served from `/dashboard`
- Test suite covering models, rules, and end-to-end API flow

## Run locally

```bash
cd backend
uv sync --extra dev
uv run uvicorn main:app --reload
```

Then open:

- API docs: `http://localhost:8000/docs`
- Dashboard: `http://localhost:8000/dashboard/`

## Local web interface

The dashboard now includes live pages for:

- order intake with an editable example payload
- rules review and rule testing
- order list and detail inspection
- manual status transitions
- export preview plus JSON/CSV download links
- demo reset and mock-order generation

## Key paths

- `backend/`: application code
- `contracts/`: JSON schemas and CSV templates
- `dashboard/`: lightweight operator UI
- `docs/`: architecture and API documentation
