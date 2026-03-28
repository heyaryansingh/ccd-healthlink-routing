# CCD-HealthLink360 Food Store Routing System - Design Specification

**Date:** 2025-03-25
**Status:** Approved
**Author:** Claude (with user collaboration)

---

## Executive Summary

This document specifies the design for a fullstack MVP routing system that transforms HealthLink360 grocery lists into CCD fulfillment operations. The system converts meal-plan-aligned grocery needs into vendor sourcing feeds, pick/pack lists, delivery manifests, and tracks fulfillment status through a manual dashboard.

### Key Decisions

| Aspect | Decision |
|--------|----------|
| **Tech Stack** | Python + FastAPI + Firebase |
| **Architecture** | Event-driven pipeline (4 stages) |
| **Input** | Mock/simulated data (integration-ready contracts) |
| **Output** | API endpoints + file export (CSV/JSON) |
| **Status Tracking** | Manual dashboard UI |
| **Validation** | Full configurable rules engine |

---

## 1. System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        CCD-HealthLink360 Routing System                      │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐  │
│  │   INGEST     │──▶│   VALIDATE   │──▶│  TRANSFORM   │──▶│   EXPORT     │  │
│  │              │   │              │   │              │   │              │  │
│  │ • POST /orders│   │ • Rules Engine│  │ • Vendor Feed│   │ • CSV files  │  │
│  │ • Mock data  │   │ • Allergies   │   │ • Pick/Pack  │   │ • JSON API   │  │
│  │ • Validation │   │ • Quantities  │   │ • Manifests  │   │ • Downloads  │  │
│  └──────────────┘   └──────────────┘   └──────────────┘   └──────────────┘  │
│         │                  │                  │                  │           │
│         └──────────────────┴──────────────────┴──────────────────┘           │
│                                     │                                        │
│                          ┌──────────▼──────────┐                             │
│                          │      FIREBASE       │                             │
│                          │  ┌───────────────┐  │                             │
│                          │  │   Firestore   │  │                             │
│                          │  │ • Orders      │  │                             │
│                          │  │ • Rules       │  │                             │
│                          │  │ • Status      │  │                             │
│                          │  └───────────────┘  │                             │
│                          │  ┌───────────────┐  │                             │
│                          │  │   Storage     │  │                             │
│                          │  │ • CSV exports │  │                             │
│                          │  │ • JSON files  │  │                             │
│                          │  └───────────────┘  │                             │
│                          └─────────────────────┘                             │
│                                     │                                        │
│                          ┌──────────▼──────────┐                             │
│                          │     DASHBOARD       │                             │
│                          │  • Order list       │                             │
│                          │  • Status updates   │                             │
│                          │  • File downloads   │                             │
│                          │  • Exception view   │                             │
│                          └─────────────────────┘                             │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Core Principles

- **Stateless pipeline**: Each stage reads input, produces output, stores to Firebase
- **Single source of truth**: Firestore holds all order state and rules config
- **Audit trail**: Every state change is logged with timestamp
- **Fail-safe**: Exceptions are captured, not swallowed — flagged for manual review

---

## 2. Data Models & Contracts

### 2.1 Input: Grocery List (from HealthLink360)

```json
{
  "grocery_list_id": "gl_abc123",
  "customer": {
    "customer_id": "cust_456",
    "name": "Jane Doe",
    "allergies": ["peanuts", "shellfish"],
    "dietary_preferences": ["low-sodium", "heart-healthy"],
    "delivery_address": {
      "street": "123 Main St",
      "city": "Oakland",
      "state": "CA",
      "zip": "94612"
    }
  },
  "meal_plan_id": "mp_789",
  "items": [
    {
      "item_id": "item_001",
      "name": "Salmon Fillet",
      "category": "protein",
      "quantity": 2,
      "unit": "lb",
      "notes": "wild-caught preferred",
      "substitution_ok": true
    }
  ],
  "delivery_window": {
    "date": "2025-03-28",
    "time_start": "14:00",
    "time_end": "18:00"
  },
  "created_at": "2025-03-25T10:00:00Z"
}
```

### 2.2 Output: Vendor Sourcing Feed

```json
{
  "feed_id": "vsf_001",
  "generated_at": "2025-03-25T10:05:00Z",
  "vendor": "Bay Area Produce Co",
  "vendor_id": "vendor_101",
  "orders": [
    {
      "order_id": "ord_abc123",
      "items": [
        {
          "sku": "SAL-WC-1LB",
          "name": "Salmon Fillet Wild-Caught",
          "quantity": 2,
          "unit": "lb",
          "unit_price": 12.99,
          "total_price": 25.98
        }
      ],
      "requested_delivery": "2025-03-27",
      "priority": "standard"
    }
  ],
  "total_items": 5,
  "total_value": 127.45
}
```

**CSV Format:**
```
feed_id,vendor_id,vendor_name,order_id,sku,item_name,quantity,unit,unit_price,total_price,requested_delivery
vsf_001,vendor_101,Bay Area Produce Co,ord_abc123,SAL-WC-1LB,Salmon Fillet Wild-Caught,2,lb,12.99,25.98,2025-03-27
```

### 2.3 Output: Pick/Pack List

```json
{
  "picklist_id": "pkl_001",
  "generated_at": "2025-03-27T06:00:00Z",
  "warehouse": "CCD Fulfillment Center",
  "orders": [
    {
      "order_id": "ord_abc123",
      "customer_name": "Jane Doe",
      "priority": 1,
      "items": [
        {
          "bin_location": "A-12-3",
          "sku": "SAL-WC-1LB",
          "name": "Salmon Fillet Wild-Caught",
          "quantity": 2,
          "unit": "lb",
          "picked": false,
          "packed": false
        }
      ],
      "special_instructions": "Keep refrigerated",
      "allergy_alert": ["peanuts", "shellfish"]
    }
  ],
  "total_orders": 12,
  "estimated_pack_time_minutes": 45
}
```

### 2.4 Output: Delivery Manifest

```json
{
  "manifest_id": "man_001",
  "generated_at": "2025-03-28T08:00:00Z",
  "driver": "Unassigned",
  "vehicle": "Refrigerated Van #3",
  "route_sequence": [
    {
      "stop": 1,
      "order_id": "ord_abc123",
      "customer_name": "Jane Doe",
      "address": "123 Main St, Oakland, CA 94612",
      "delivery_window": "14:00-18:00",
      "package_count": 2,
      "special_instructions": "Leave at door if not home",
      "contact_phone": "510-555-1234"
    }
  ],
  "total_stops": 8,
  "estimated_duration_minutes": 180
}
```

### 2.5 Fulfillment Status Event

```json
{
  "event_id": "evt_001",
  "order_id": "ord_abc123",
  "timestamp": "2025-03-28T14:32:00Z",
  "status": "delivered",
  "previous_status": "out_for_delivery",
  "updated_by": "staff_jane",
  "notes": "Left with neighbor at #125",
  "location": {
    "lat": 37.8044,
    "lng": -122.2712
  }
}
```

**Status Flow:**
```
pending → validated → sourcing → packed → out_for_delivery → delivered
                                      ↘ exception (at any point)
```

### 2.6 Rules Configuration Schema

```json
{
  "rule_id": "rule_001",
  "rule_type": "allergy_exclusion",
  "name": "Peanut Allergy Block",
  "active": true,
  "conditions": {
    "customer_allergy_contains": "peanuts"
  },
  "actions": {
    "block_items_containing": ["peanut", "groundnut", "arachis"],
    "suggest_substitution": true
  },
  "priority": 100,
  "created_at": "2025-03-01T00:00:00Z"
}
```

**Rule Types:**
- `allergy_exclusion` — Block items based on allergies
- `quantity_limit` — Max quantity per item/order
- `substitution` — Auto-suggest replacements
- `cutoff_time` — Order deadline for next-day delivery
- `vendor_preference` — Preferred vendor for item categories
- `delivery_zone` — Validate delivery address
- `dietary_flag` — Apply dietary restrictions

---

## 3. Pipeline Stages

### 3.1 INGEST Stage

**Purpose:** Receive grocery lists, create order records, trigger pipeline.

**Endpoints:**
- `POST /api/orders` → Create new order
- `POST /api/orders/batch` → Bulk create orders
- `GET /api/orders/{id}` → Get order details
- `GET /api/orders` → List orders (filtered)
- `POST /api/mock/generate?count=10` → Generate test orders

**Processing:**
1. Parse incoming grocery list JSON
2. Assign order_id (ord_xxxx)
3. Set status = "pending"
4. Store raw input in Firestore
5. Return order_id to caller
6. Trigger VALIDATE stage (async)

### 3.2 VALIDATE Stage

**Purpose:** Apply rules engine, check allergies, quantities, cutoffs.

**Validation Sequence:**
1. **SCHEMA CHECK** — Required fields, data types, recognized units
2. **ALLERGY CHECK** — Scan items against customer allergies
3. **QUANTITY CHECK** — Within min/max limits
4. **CUTOFF CHECK** — Order before deadline, delivery achievable
5. **SUBSTITUTION CHECK** — Pre-compute alternatives for flagged items

**Output:**
```json
{
  "validation_result": "passed | failed | warnings",
  "issues": [...],
  "substitutions_suggested": [...],
  "validated_at": "timestamp"
}
```

### 3.3 TRANSFORM Stage

**Purpose:** Convert validated orders into operational outputs.

**Transformers:**
- **Vendor Sourcing Transformer** — Group by vendor, match SKUs, calculate pricing
- **Pick/Pack Transformer** — Sort by bin location, add allergy alerts
- **Delivery Manifest Transformer** — Group by zone, optimize route sequence

### 3.4 EXPORT Stage

**Purpose:** Generate downloadable files, expose API endpoints.

**Endpoints:**
- `GET /api/exports` → List all exports
- `GET /api/exports/vendor-feeds?date=YYYY-MM-DD` → Get vendor feeds
- `GET /api/exports/vendor-feeds/download?format=csv` → Download CSV
- `GET /api/exports/picklists?date=YYYY-MM-DD` → Get pick lists
- `GET /api/exports/manifests?date=YYYY-MM-DD` → Get manifests

---

## 4. Rules Engine

### 4.1 Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Rules     │    │   Engine    │    │   Results   │
│   Store     │───▶│   Core      │───▶│   Handler   │
│ (Firestore) │    │ (Evaluator) │    │  (Actions)  │
└─────────────┘    └─────────────┘    └─────────────┘
                         │
                  ┌──────▼──────┐
                  │   Context   │
                  │  (Order +   │
                  │  Customer)  │
                  └─────────────┘
```

### 4.2 Rule Definition

```python
class Rule:
    rule_id: str
    name: str
    description: str
    rule_type: str
    active: bool
    priority: int       # Higher = evaluated first
    conditions: list[RuleCondition]  # ALL must match (AND)
    actions: list[RuleAction]
    created_at: datetime
    updated_at: datetime
```

### 4.3 Pre-configured Rules

1. **Peanut Allergy Protection** (priority: 100) — Block peanut-containing items
2. **Next-Day Delivery Cutoff** (priority: 90) — 6 PM deadline enforcement
3. **Protein Quantity Limit** (priority: 50) — Max 10 lbs per protein item
4. **Low-Sodium Diet Flag** (priority: 40) — Warn on high-sodium items

### 4.4 Rules Management API

- `POST /api/rules` → Create rule
- `GET /api/rules` → List rules
- `PUT /api/rules/{id}` → Update rule
- `DELETE /api/rules/{id}` → Deactivate rule
- `POST /api/rules/{id}/test` → Test against sample order

---

## 5. Dashboard UI

### 5.1 Views

1. **Main Dashboard** — Order counts by status, order list with filters
2. **Order Detail** — Customer info, items, status buttons, history
3. **Exceptions** — Queue of orders requiring attention
4. **Exports/Downloads** — Vendor feeds, pick lists, manifests by date
5. **Rules Management** — CRUD for business rules

### 5.2 Tech Stack

| Component | Technology |
|-----------|------------|
| Framework | React + Vite |
| Styling | Tailwind CSS |
| State | React Query |
| Auth | Firebase Auth |
| Hosting | Firebase Hosting |

### 5.3 Debug Panel (Development Only)

- API connection status
- Request log with timing
- Quick actions: Generate mock order, Reset DB, Reload rules
- Firebase Emulator UI integration (http://localhost:4000)

---

## 6. Project Structure

```
ccd-healthlink-routing/
├── backend/                     # Python FastAPI service
│   ├── api/                     # Route handlers
│   ├── pipeline/                # Stage logic (ingest, validate, transform, export)
│   ├── rules/                   # Rules engine
│   ├── transformers/            # Output generators
│   ├── models/                  # Pydantic models
│   ├── services/                # Firebase integration
│   ├── config/                  # Settings
│   └── tests/                   # Tests + scenarios/
│
├── dashboard/                   # React frontend
│   └── src/
│       ├── pages/               # Dashboard, OrderDetail, Exceptions, Exports
│       ├── components/          # Reusable UI components
│       ├── hooks/               # Data fetching hooks
│       └── services/            # API client
│
├── contracts/                   # JSON schemas + CSV templates
├── docs/                        # Handoff documentation
├── scripts/                     # Utility scripts
└── firebase/                    # Firebase configuration
```

**Estimated file count:** ~75 files

---

## 7. Testing Strategy

### 7.1 Test Pyramid

- **Unit Tests (50+):** Rules engine, transformers, validators
- **Integration Tests (15):** API + Firebase pipeline flows
- **E2E Tests (5):** Dashboard workflows (Playwright)

### 7.2 Test Scenarios (50 total)

| Category | Count |
|----------|-------|
| Happy Path | 10 |
| Allergy Handling | 8 |
| Quantity Validation | 6 |
| Cutoff Time | 5 |
| Substitution Logic | 6 |
| Delivery Zones | 5 |
| Edge Cases | 5 |
| Error Handling | 5 |

### 7.3 Evaluation Checklist

- [ ] Create order via API
- [ ] Validation runs automatically
- [ ] Rules engine applies correctly
- [ ] Outputs generated (vendor feed, picklist, manifest)
- [ ] JSON/CSV exports download successfully
- [ ] Dashboard shows correct data
- [ ] Status updates work
- [ ] Exception queue functions
- [ ] All 50 scenarios pass

---

## 8. Error Handling & Debugging

### 8.1 Error Layers

1. **Input Validation** — Pydantic returns 422 with field errors
2. **Business Rules** — Returns 200 with validation_status: "failed"
3. **System Errors** — Returns 500 with error_id for tracking

### 8.2 Development Debugging

- **Swagger UI:** http://localhost:8000/docs
- **Firebase Emulator UI:** http://localhost:4000
- **Debug endpoints:** `/debug/config`, `/debug/pipeline/{order_id}`, `/debug/rules/test`
- **Dashboard debug panel:** Request log, quick actions, status indicators

### 8.3 Logging

- Development: Pretty console output with colors (structlog)
- Production: JSON structured logs

---

## 9. Deliverables Summary

Per internship requirements:

| Deliverable | Location |
|-------------|----------|
| Working routing MVP | `backend/` + `dashboard/` |
| Export formats (CSV/JSON) | `contracts/templates/` |
| Status loop & exception handling | Dashboard exceptions view |
| Test pack (50 scenarios) | `backend/tests/scenarios/` |
| Handoff kit | `docs/` directory |

---

## 10. Interview Talking Points

When explaining this system in interviews:

1. **Architecture Choice:** "I used an event-driven pipeline because each stage is independently testable and the flow is easy to explain."

2. **Rules Engine:** "Instead of hardcoding business logic, I built a configurable rules engine. This means CCD can add new allergy rules without code changes."

3. **Data Contracts:** "I defined JSON schemas first as contracts between HealthLink360 and CCD. This ensures both teams agree on data format before building."

4. **Testing Strategy:** "I created 50 test scenarios covering happy paths, edge cases, and error conditions. The evaluation checklist ensures nothing is missed."

5. **Trade-offs:** "For the MVP, I chose simplicity over optimization. Route sequencing uses basic proximity sorting instead of a complex TSP algorithm — that can be added later."

---

## Appendix: API Reference Summary

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/orders` | POST | Create order |
| `/api/orders` | GET | List orders |
| `/api/orders/{id}` | GET | Get order |
| `/api/orders/{id}/status` | PUT | Update status |
| `/api/exports` | GET | List exports |
| `/api/exports/vendor-feeds` | GET | Get vendor feeds |
| `/api/exports/picklists` | GET | Get pick lists |
| `/api/exports/manifests` | GET | Get manifests |
| `/api/rules` | GET/POST | List/create rules |
| `/api/rules/{id}` | GET/PUT/DELETE | Manage rule |
| `/api/mock/generate` | POST | Generate test data |
