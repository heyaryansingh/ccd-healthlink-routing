# CCD-HealthLink360 Routing MVP

## Overview

This MVP implements the design spec as a synchronous event-style pipeline:

1. Ingest a grocery list into an order record.
2. Validate it with configurable rules.
3. Transform validated orders into vendor feeds, a pick list, and a delivery manifest.
4. Expose JSON and CSV exports for CCD staff.

The persistence layer is an in-memory repository behind a Firebase-compatible service contract. That keeps the code runnable locally now while preserving a clean seam for Firestore/Storage later.

## Backend Structure

- `backend/models`: contracts for customers, orders, rules, status events, and exports
- `backend/rules`: rule definitions and the validation engine
- `backend/pipeline`: ingest, validate, transform, and export helpers
- `backend/transformers`: vendor feed, pick list, manifest, and CSV generators
- `backend/api`: FastAPI endpoints for orders, rules, exports, and mock data
- `backend/services`: repository abstraction

## MVP Workflow

- `POST /api/orders` creates and immediately processes an order.
- Passing orders become `validated`; failing orders become `exception`.
- Export endpoints regenerate operational artifacts from all active validated/in-flight orders.
- Status transitions are logged as status events and drive the manual fulfillment loop.

## Local Run

```bash
cd backend
uv sync --extra dev
uv run uvicorn main:app --reload
```

Docs are then available at `http://localhost:8000/docs`.
