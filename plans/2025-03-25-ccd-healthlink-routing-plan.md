# CCD-HealthLink360 Routing System Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a fullstack MVP that transforms grocery lists into vendor feeds, pick/pack lists, and delivery manifests with configurable validation rules and a manual status dashboard.

**Architecture:** Event-driven pipeline (Ingest → Validate → Transform → Export) with Firebase backend. React dashboard for CCD staff to track orders and update fulfillment status.

**Tech Stack:** Python 3.11+, FastAPI, Firebase (Firestore + Storage), React 18, Vite, Tailwind CSS, pytest

**Spec:** `docs/superpowers/specs/2025-03-25-ccd-healthlink-routing-design.md`

---

## File Structure

```
ccd-healthlink-routing/
├── backend/
│   ├── pyproject.toml
│   ├── main.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── order.py
│   │   ├── customer.py
│   │   ├── exports.py
│   │   ├── status.py
│   │   └── rules.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── orders.py
│   │   ├── exports.py
│   │   ├── rules.py
│   │   ├── status.py
│   │   └── mock.py
│   ├── pipeline/
│   │   ├── __init__.py
│   │   ├── ingest.py
│   │   ├── validate.py
│   │   ├── transform.py
│   │   └── export.py
│   ├── rules/
│   │   ├── __init__.py
│   │   ├── engine.py
│   │   ├── conditions.py
│   │   ├── actions.py
│   │   └── defaults.py
│   ├── transformers/
│   │   ├── __init__.py
│   │   ├── vendor_feed.py
│   │   ├── picklist.py
│   │   ├── manifest.py
│   │   └── csv_writer.py
│   ├── services/
│   │   ├── __init__.py
│   │   └── firebase.py
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       ├── test_models.py
│       ├── test_rules_engine.py
│       ├── test_pipeline.py
│       ├── test_transformers.py
│       └── scenarios/
│           └── (50 JSON test scenarios)
├── dashboard/
│   ├── package.json
│   ├── vite.config.ts
│   ├── index.html
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── pages/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── services/
│   │   └── types/
│   └── tests/
├── contracts/
│   ├── grocery_list.schema.json
│   ├── vendor_feed.schema.json
│   ├── picklist.schema.json
│   ├── manifest.schema.json
│   └── templates/
├── firebase/
│   ├── firebase.json
│   ├── firestore.rules
│   └── firestore.indexes.json
└── docs/
    ├── architecture.md
    ├── api-reference.md
    └── backlog.md
```

---

## Chunk 1: Project Setup & Data Models

### Task 1: Initialize Project Structure

**Files:**
- Create: `ccd-healthlink-routing/backend/pyproject.toml`
- Create: `ccd-healthlink-routing/backend/main.py`
- Create: `ccd-healthlink-routing/backend/config/__init__.py`
- Create: `ccd-healthlink-routing/backend/config/settings.py`

- [ ] **Step 1: Create project directory**

```bash
mkdir -p ccd-healthlink-routing/backend
cd ccd-healthlink-routing/backend
```

- [ ] **Step 2: Create pyproject.toml**

```toml
[project]
name = "ccd-healthlink-routing"
version = "0.1.0"
description = "Food store routing system for CCD-HealthLink360"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.109.0",
    "uvicorn[standard]>=0.27.0",
    "pydantic>=2.5.0",
    "pydantic-settings>=2.1.0",
    "firebase-admin>=6.4.0",
    "python-multipart>=0.0.6",
    "structlog>=24.1.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "pytest-cov>=4.1.0",
    "httpx>=0.26.0",
    "ruff>=0.1.0",
]

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]

[tool.ruff]
line-length = 100
target-version = "py311"
```

- [ ] **Step 3: Create settings.py**

```python
# backend/config/settings.py
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    environment: str = "development"
    debug: bool = True

    # Firebase
    firebase_project_id: str = "ccd-healthlink-routing"
    firebase_emulator_host: str | None = None

    # API
    api_prefix: str = "/api"
    cors_origins: list[str] = ["http://localhost:5173"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()
```

- [ ] **Step 4: Create config __init__.py**

```python
# backend/config/__init__.py
from .settings import Settings, get_settings

__all__ = ["Settings", "get_settings"]
```

- [ ] **Step 5: Create main.py entry point**

```python
# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import get_settings

settings = get_settings()

app = FastAPI(
    title="CCD-HealthLink Routing API",
    description="Grocery fulfillment routing service",
    version="0.1.0",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "environment": settings.environment}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=settings.debug)
```

- [ ] **Step 6: Install dependencies and verify**

```bash
cd ccd-healthlink-routing/backend
pip install -e ".[dev]"
python main.py
# Verify: http://localhost:8000/health returns {"status": "healthy"}
```

- [ ] **Step 7: Commit**

```bash
git add .
git commit -m "feat: initialize backend project structure with FastAPI"
```

---

### Task 2: Create Core Data Models

**Files:**
- Create: `backend/models/__init__.py`
- Create: `backend/models/customer.py`
- Create: `backend/models/order.py`
- Create: `backend/tests/test_models.py`

- [ ] **Step 1: Write failing test for Customer model**

```python
# backend/tests/test_models.py
import pytest
from models.customer import Customer, Address


def test_customer_with_allergies():
    customer = Customer(
        customer_id="cust_123",
        name="Jane Doe",
        allergies=["peanuts", "shellfish"],
        dietary_preferences=["low-sodium"],
        delivery_address=Address(
            street="123 Main St",
            city="Oakland",
            state="CA",
            zip="94612"
        )
    )
    assert customer.customer_id == "cust_123"
    assert "peanuts" in customer.allergies
    assert customer.delivery_address.zip == "94612"


def test_customer_without_allergies():
    customer = Customer(
        customer_id="cust_456",
        name="John Smith",
        allergies=[],
        dietary_preferences=[],
        delivery_address=Address(
            street="456 Oak Ave",
            city="Oakland",
            state="CA",
            zip="94610"
        )
    )
    assert customer.allergies == []
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd ccd-healthlink-routing/backend
pytest tests/test_models.py -v
```
Expected: FAIL with "ModuleNotFoundError: No module named 'models'"

- [ ] **Step 3: Create models/__init__.py**

```python
# backend/models/__init__.py
from .customer import Customer, Address
from .order import Order, Item, DeliveryWindow, GroceryList

__all__ = [
    "Customer",
    "Address",
    "Order",
    "Item",
    "DeliveryWindow",
    "GroceryList",
]
```

- [ ] **Step 4: Create customer.py model**

```python
# backend/models/customer.py
from pydantic import BaseModel, Field


class Address(BaseModel):
    street: str
    city: str
    state: str = Field(max_length=2)
    zip: str = Field(pattern=r"^\d{5}$")


class Customer(BaseModel):
    customer_id: str
    name: str
    allergies: list[str] = Field(default_factory=list)
    dietary_preferences: list[str] = Field(default_factory=list)
    delivery_address: Address
    contact_phone: str | None = None
```

- [ ] **Step 5: Run test to verify it passes**

```bash
pytest tests/test_models.py::test_customer_with_allergies -v
pytest tests/test_models.py::test_customer_without_allergies -v
```
Expected: PASS

- [ ] **Step 6: Write failing test for Order model**

```python
# backend/tests/test_models.py (append)

from models.order import Order, Item, DeliveryWindow, GroceryList
from datetime import date, time


def test_order_creation():
    order = Order(
        order_id="ord_abc123",
        grocery_list_id="gl_001",
        customer_id="cust_123",
        status="pending",
        items=[
            Item(
                item_id="item_001",
                name="Salmon Fillet",
                category="protein",
                quantity=2.0,
                unit="lb",
                substitution_ok=True
            )
        ],
        delivery_window=DeliveryWindow(
            date=date(2025, 3, 28),
            time_start=time(14, 0),
            time_end=time(18, 0)
        )
    )
    assert order.order_id == "ord_abc123"
    assert order.status == "pending"
    assert len(order.items) == 1
    assert order.items[0].quantity == 2.0


def test_item_with_notes():
    item = Item(
        item_id="item_002",
        name="Broccoli",
        category="produce",
        quantity=1,
        unit="bunch",
        notes="organic preferred",
        substitution_ok=False
    )
    assert item.notes == "organic preferred"
    assert item.substitution_ok is False
```

- [ ] **Step 7: Create order.py model**

```python
# backend/models/order.py
from pydantic import BaseModel, Field
from datetime import date, time, datetime
from enum import Enum


class OrderStatus(str, Enum):
    PENDING = "pending"
    VALIDATED = "validated"
    SOURCING = "sourcing"
    PACKED = "packed"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    EXCEPTION = "exception"


class Item(BaseModel):
    item_id: str
    name: str
    category: str
    quantity: float = Field(gt=0)
    unit: str
    notes: str | None = None
    substitution_ok: bool = True


class DeliveryWindow(BaseModel):
    date: date
    time_start: time
    time_end: time


class GroceryList(BaseModel):
    grocery_list_id: str
    customer_id: str
    meal_plan_id: str | None = None
    items: list[Item]
    delivery_window: DeliveryWindow
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Order(BaseModel):
    order_id: str
    grocery_list_id: str
    customer_id: str
    status: OrderStatus = OrderStatus.PENDING
    items: list[Item]
    delivery_window: DeliveryWindow
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    validation_result: dict | None = None
```

- [ ] **Step 8: Run all model tests**

```bash
pytest tests/test_models.py -v
```
Expected: All PASS

- [ ] **Step 9: Commit**

```bash
git add .
git commit -m "feat: add Customer and Order data models with validation"
```

---

### Task 3: Create Export Data Models

**Files:**
- Create: `backend/models/exports.py`
- Modify: `backend/models/__init__.py`
- Modify: `backend/tests/test_models.py`

- [ ] **Step 1: Write failing test for export models**

```python
# backend/tests/test_models.py (append)

from models.exports import VendorFeed, VendorFeedItem, PickList, PickListOrder, Manifest, ManifestStop
from datetime import datetime, date


def test_vendor_feed_creation():
    feed = VendorFeed(
        feed_id="vsf_001",
        vendor_id="vendor_101",
        vendor_name="Bay Area Produce",
        items=[
            VendorFeedItem(
                order_id="ord_abc123",
                sku="SAL-WC-1LB",
                name="Salmon Fillet",
                quantity=2.0,
                unit="lb",
                unit_price=12.99
            )
        ],
        requested_delivery=date(2025, 3, 27)
    )
    assert feed.feed_id == "vsf_001"
    assert feed.items[0].total_price == 25.98


def test_picklist_creation():
    picklist = PickList(
        picklist_id="pkl_001",
        warehouse="CCD Fulfillment Center",
        orders=[
            PickListOrder(
                order_id="ord_abc123",
                customer_name="Jane Doe",
                priority=1,
                items=[],
                allergy_alerts=["peanuts"]
            )
        ]
    )
    assert picklist.picklist_id == "pkl_001"
    assert "peanuts" in picklist.orders[0].allergy_alerts


def test_manifest_creation():
    manifest = Manifest(
        manifest_id="man_001",
        vehicle="Refrigerated Van #3",
        stops=[
            ManifestStop(
                stop=1,
                order_id="ord_abc123",
                customer_name="Jane Doe",
                address="123 Main St, Oakland, CA 94612",
                delivery_window="14:00-18:00",
                package_count=2
            )
        ]
    )
    assert manifest.manifest_id == "man_001"
    assert manifest.stops[0].stop == 1
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_models.py::test_vendor_feed_creation -v
```
Expected: FAIL

- [ ] **Step 3: Create exports.py**

```python
# backend/models/exports.py
from pydantic import BaseModel, Field, computed_field
from datetime import datetime, date


class VendorFeedItem(BaseModel):
    order_id: str
    sku: str
    name: str
    quantity: float
    unit: str
    unit_price: float

    @computed_field
    @property
    def total_price(self) -> float:
        return round(self.quantity * self.unit_price, 2)


class VendorFeed(BaseModel):
    feed_id: str
    vendor_id: str
    vendor_name: str
    items: list[VendorFeedItem]
    requested_delivery: date
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    @computed_field
    @property
    def total_items(self) -> int:
        return len(self.items)

    @computed_field
    @property
    def total_value(self) -> float:
        return round(sum(item.total_price for item in self.items), 2)


class PickListItem(BaseModel):
    bin_location: str
    sku: str
    name: str
    quantity: float
    unit: str
    picked: bool = False
    packed: bool = False


class PickListOrder(BaseModel):
    order_id: str
    customer_name: str
    priority: int
    items: list[PickListItem] = Field(default_factory=list)
    special_instructions: str | None = None
    allergy_alerts: list[str] = Field(default_factory=list)


class PickList(BaseModel):
    picklist_id: str
    warehouse: str
    orders: list[PickListOrder]
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    @computed_field
    @property
    def total_orders(self) -> int:
        return len(self.orders)


class ManifestStop(BaseModel):
    stop: int
    order_id: str
    customer_name: str
    address: str
    delivery_window: str
    package_count: int
    special_instructions: str | None = None
    contact_phone: str | None = None


class Manifest(BaseModel):
    manifest_id: str
    driver: str = "Unassigned"
    vehicle: str
    stops: list[ManifestStop]
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    @computed_field
    @property
    def total_stops(self) -> int:
        return len(self.stops)
```

- [ ] **Step 4: Update models/__init__.py**

```python
# backend/models/__init__.py
from .customer import Customer, Address
from .order import Order, Item, DeliveryWindow, GroceryList, OrderStatus
from .exports import (
    VendorFeed, VendorFeedItem,
    PickList, PickListOrder, PickListItem,
    Manifest, ManifestStop
)

__all__ = [
    "Customer", "Address",
    "Order", "Item", "DeliveryWindow", "GroceryList", "OrderStatus",
    "VendorFeed", "VendorFeedItem",
    "PickList", "PickListOrder", "PickListItem",
    "Manifest", "ManifestStop",
]
```

- [ ] **Step 5: Run all tests**

```bash
pytest tests/test_models.py -v
```
Expected: All PASS

- [ ] **Step 6: Commit**

```bash
git add .
git commit -m "feat: add export models (VendorFeed, PickList, Manifest)"
```

---

### Task 4: Create Rules Data Models

**Files:**
- Create: `backend/models/rules.py`
- Create: `backend/models/status.py`
- Modify: `backend/models/__init__.py`
- Modify: `backend/tests/test_models.py`

- [ ] **Step 1: Write failing test for Rule model**

```python
# backend/tests/test_models.py (append)

from models.rules import Rule, RuleCondition, RuleAction, RuleType


def test_rule_creation():
    rule = Rule(
        rule_id="rule_001",
        name="Peanut Allergy Block",
        description="Block items containing peanuts for allergic customers",
        rule_type=RuleType.ALLERGY_EXCLUSION,
        priority=100,
        conditions=[
            RuleCondition(
                field="customer.allergies",
                operator="contains",
                value="peanuts"
            )
        ],
        actions=[
            RuleAction(
                action_type="block",
                target="items",
                params={"keywords": ["peanut", "groundnut"]}
            )
        ]
    )
    assert rule.rule_id == "rule_001"
    assert rule.priority == 100
    assert rule.active is True
```

- [ ] **Step 2: Create rules.py**

```python
# backend/models/rules.py
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class RuleType(str, Enum):
    ALLERGY_EXCLUSION = "allergy_exclusion"
    QUANTITY_LIMIT = "quantity_limit"
    SUBSTITUTION = "substitution"
    CUTOFF_TIME = "cutoff_time"
    VENDOR_PREFERENCE = "vendor_preference"
    DELIVERY_ZONE = "delivery_zone"
    DIETARY_FLAG = "dietary_flag"


class RuleCondition(BaseModel):
    field: str
    operator: str  # contains, equals, greater_than, less_than, in_list
    value: str | int | float | list


class RuleAction(BaseModel):
    action_type: str  # block, warn, substitute, modify, flag, limit, validate
    target: str
    params: dict = Field(default_factory=dict)


class Rule(BaseModel):
    rule_id: str
    name: str
    description: str = ""
    rule_type: RuleType
    active: bool = True
    priority: int = Field(ge=1, le=100, default=50)
    conditions: list[RuleCondition]
    actions: list[RuleAction]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

- [ ] **Step 3: Create status.py**

```python
# backend/models/status.py
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class ValidationStatus(str, Enum):
    PASSED = "passed"
    FAILED = "failed"
    WARNINGS = "warnings"


class IssueSeverity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ValidationIssue(BaseModel):
    rule_id: str
    issue_type: str
    severity: IssueSeverity
    message: str
    item_id: str | None = None
    details: dict = Field(default_factory=dict)


class SubstitutionSuggestion(BaseModel):
    original_item_id: str
    original_item_name: str
    suggested_item_name: str
    suggested_sku: str | None = None
    reason: str


class ValidationResult(BaseModel):
    status: ValidationStatus
    issues: list[ValidationIssue] = Field(default_factory=list)
    substitutions: list[SubstitutionSuggestion] = Field(default_factory=list)
    validated_at: datetime = Field(default_factory=datetime.utcnow)
    halted_by: str | None = None


class StatusEvent(BaseModel):
    event_id: str
    order_id: str
    status: str
    previous_status: str | None = None
    updated_by: str
    notes: str | None = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
```

- [ ] **Step 4: Update models/__init__.py with all models**

```python
# backend/models/__init__.py
from .customer import Customer, Address
from .order import Order, Item, DeliveryWindow, GroceryList, OrderStatus
from .exports import (
    VendorFeed, VendorFeedItem,
    PickList, PickListOrder, PickListItem,
    Manifest, ManifestStop
)
from .rules import Rule, RuleCondition, RuleAction, RuleType
from .status import (
    ValidationResult, ValidationIssue, ValidationStatus,
    SubstitutionSuggestion, IssueSeverity, StatusEvent
)

__all__ = [
    "Customer", "Address",
    "Order", "Item", "DeliveryWindow", "GroceryList", "OrderStatus",
    "VendorFeed", "VendorFeedItem",
    "PickList", "PickListOrder", "PickListItem",
    "Manifest", "ManifestStop",
    "Rule", "RuleCondition", "RuleAction", "RuleType",
    "ValidationResult", "ValidationIssue", "ValidationStatus",
    "SubstitutionSuggestion", "IssueSeverity", "StatusEvent",
]
```

- [ ] **Step 5: Run all model tests**

```bash
pytest tests/test_models.py -v
```
Expected: All PASS

- [ ] **Step 6: Commit**

```bash
git add .
git commit -m "feat: add Rule and Status models for validation engine"
```

---

## End of Chunk 1

Chunk 1 establishes the foundation: project structure and all data models. The models are now ready for the pipeline and API implementation in Chunk 2.

---

## Chunk 2: Firebase Service & Rules Engine

### Task 5: Create Firebase Service

**Files:**
- Create: `backend/services/__init__.py`
- Create: `backend/services/firebase.py`
- Create: `backend/tests/conftest.py`

- [ ] **Step 1: Create services/__init__.py**

```python
# backend/services/__init__.py
from .firebase import FirebaseService, get_firebase

__all__ = ["FirebaseService", "get_firebase"]
```

- [ ] **Step 2: Create firebase.py service**

```python
# backend/services/firebase.py
from firebase_admin import credentials, firestore, storage, initialize_app
from google.cloud.firestore import Client as FirestoreClient
from config import get_settings
from functools import lru_cache
import json


class FirebaseService:
    def __init__(self):
        self.settings = get_settings()
        self._db: FirestoreClient | None = None
        self._bucket = None
        self._initialized = False

    def _initialize(self):
        if self._initialized:
            return

        if self.settings.firebase_emulator_host:
            # Use emulator
            import os
            os.environ["FIRESTORE_EMULATOR_HOST"] = self.settings.firebase_emulator_host
            initialize_app(options={"projectId": self.settings.firebase_project_id})
        else:
            # Use real credentials (expects GOOGLE_APPLICATION_CREDENTIALS env var)
            initialize_app()

        self._db = firestore.client()
        self._initialized = True

    @property
    def db(self) -> FirestoreClient:
        if not self._initialized:
            self._initialize()
        return self._db

    # Orders collection
    async def create_order(self, order_data: dict) -> str:
        doc_ref = self.db.collection("orders").document(order_data["order_id"])
        doc_ref.set(order_data)
        return order_data["order_id"]

    async def get_order(self, order_id: str) -> dict | None:
        doc = self.db.collection("orders").document(order_id).get()
        return doc.to_dict() if doc.exists else None

    async def update_order(self, order_id: str, updates: dict) -> bool:
        doc_ref = self.db.collection("orders").document(order_id)
        doc_ref.update(updates)
        return True

    async def list_orders(self, status: str | None = None, limit: int = 50) -> list[dict]:
        query = self.db.collection("orders")
        if status:
            query = query.where("status", "==", status)
        query = query.limit(limit).order_by("created_at", direction=firestore.Query.DESCENDING)
        return [doc.to_dict() for doc in query.stream()]

    # Rules collection
    async def get_active_rules(self) -> list[dict]:
        query = self.db.collection("rules").where("active", "==", True).order_by("priority", direction=firestore.Query.DESCENDING)
        return [doc.to_dict() for doc in query.stream()]

    async def create_rule(self, rule_data: dict) -> str:
        doc_ref = self.db.collection("rules").document(rule_data["rule_id"])
        doc_ref.set(rule_data)
        return rule_data["rule_id"]

    async def get_rule(self, rule_id: str) -> dict | None:
        doc = self.db.collection("rules").document(rule_id).get()
        return doc.to_dict() if doc.exists else None

    # Customers collection
    async def get_customer(self, customer_id: str) -> dict | None:
        doc = self.db.collection("customers").document(customer_id).get()
        return doc.to_dict() if doc.exists else None

    async def create_customer(self, customer_data: dict) -> str:
        doc_ref = self.db.collection("customers").document(customer_data["customer_id"])
        doc_ref.set(customer_data)
        return customer_data["customer_id"]

    # Status events collection
    async def add_status_event(self, event_data: dict) -> str:
        doc_ref = self.db.collection("status_events").document(event_data["event_id"])
        doc_ref.set(event_data)
        return event_data["event_id"]


@lru_cache
def get_firebase() -> FirebaseService:
    return FirebaseService()
```

- [ ] **Step 3: Create test fixtures in conftest.py**

```python
# backend/tests/conftest.py
import pytest
from datetime import date, time
from models import Customer, Address, Order, Item, DeliveryWindow


@pytest.fixture
def sample_customer():
    return Customer(
        customer_id="cust_test_001",
        name="Test Customer",
        allergies=["peanuts"],
        dietary_preferences=["low-sodium"],
        delivery_address=Address(
            street="100 Test St",
            city="Oakland",
            state="CA",
            zip="94612"
        ),
        contact_phone="510-555-0001"
    )


@pytest.fixture
def sample_order(sample_customer):
    return Order(
        order_id="ord_test_001",
        grocery_list_id="gl_test_001",
        customer_id=sample_customer.customer_id,
        items=[
            Item(
                item_id="item_001",
                name="Salmon Fillet",
                category="protein",
                quantity=2.0,
                unit="lb",
                substitution_ok=True
            ),
            Item(
                item_id="item_002",
                name="Broccoli",
                category="produce",
                quantity=1,
                unit="bunch"
            )
        ],
        delivery_window=DeliveryWindow(
            date=date(2025, 3, 28),
            time_start=time(14, 0),
            time_end=time(18, 0)
        )
    )


@pytest.fixture
def sample_order_with_allergy_conflict(sample_customer):
    return Order(
        order_id="ord_test_002",
        grocery_list_id="gl_test_002",
        customer_id=sample_customer.customer_id,
        items=[
            Item(
                item_id="item_003",
                name="Peanut Butter",
                category="pantry",
                quantity=1,
                unit="jar",
                substitution_ok=True
            )
        ],
        delivery_window=DeliveryWindow(
            date=date(2025, 3, 28),
            time_start=time(14, 0),
            time_end=time(18, 0)
        )
    )
```

- [ ] **Step 4: Commit**

```bash
git add .
git commit -m "feat: add Firebase service with Firestore operations"
```

---

### Task 6: Create Rules Engine Core

**Files:**
- Create: `backend/rules/__init__.py`
- Create: `backend/rules/engine.py`
- Create: `backend/rules/conditions.py`
- Create: `backend/tests/test_rules_engine.py`

- [ ] **Step 1: Write failing test for rules engine**

```python
# backend/tests/test_rules_engine.py
import pytest
from rules.engine import RulesEngine
from rules.conditions import evaluate_condition
from models import Rule, RuleCondition, RuleAction, RuleType, Customer, Address


@pytest.fixture
def allergy_rule():
    return Rule(
        rule_id="rule_allergy_peanut",
        name="Peanut Allergy Block",
        rule_type=RuleType.ALLERGY_EXCLUSION,
        priority=100,
        conditions=[
            RuleCondition(
                field="customer.allergies",
                operator="contains",
                value="peanuts"
            )
        ],
        actions=[
            RuleAction(
                action_type="block",
                target="items",
                params={"keywords": ["peanut", "groundnut"]}
            )
        ]
    )


def test_condition_contains_match():
    condition = RuleCondition(
        field="customer.allergies",
        operator="contains",
        value="peanuts"
    )
    context = {"customer": {"allergies": ["peanuts", "shellfish"]}}
    assert evaluate_condition(condition, context) is True


def test_condition_contains_no_match():
    condition = RuleCondition(
        field="customer.allergies",
        operator="contains",
        value="dairy"
    )
    context = {"customer": {"allergies": ["peanuts"]}}
    assert evaluate_condition(condition, context) is False


def test_engine_evaluates_rules(allergy_rule, sample_customer, sample_order_with_allergy_conflict):
    engine = RulesEngine(rules=[allergy_rule])
    context = {
        "customer": sample_customer.model_dump(),
        "order": sample_order_with_allergy_conflict.model_dump()
    }
    result = engine.evaluate(context)
    assert result.status.value in ["failed", "warnings"]
    assert len(result.issues) > 0
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_rules_engine.py -v
```
Expected: FAIL

- [ ] **Step 3: Create rules/__init__.py**

```python
# backend/rules/__init__.py
from .engine import RulesEngine
from .conditions import evaluate_condition
from .actions import execute_action
from .defaults import get_default_rules

__all__ = ["RulesEngine", "evaluate_condition", "execute_action", "get_default_rules"]
```

- [ ] **Step 4: Create conditions.py**

```python
# backend/rules/conditions.py
from models import RuleCondition


def get_nested_value(obj: dict, field: str):
    """Get value from nested dict using dot notation (e.g., 'customer.allergies')"""
    keys = field.split(".")
    value = obj
    for key in keys:
        if isinstance(value, dict):
            value = value.get(key)
        else:
            return None
        if value is None:
            return None
    return value


def evaluate_condition(condition: RuleCondition, context: dict) -> bool:
    """Evaluate a single condition against context"""
    field_value = get_nested_value(context, condition.field)

    if field_value is None:
        return False

    operator = condition.operator
    target_value = condition.value

    if operator == "contains":
        if isinstance(field_value, list):
            return target_value in field_value
        elif isinstance(field_value, str):
            return target_value in field_value
        return False

    elif operator == "equals":
        return field_value == target_value

    elif operator == "not_equals":
        return field_value != target_value

    elif operator == "greater_than":
        return field_value > target_value

    elif operator == "less_than":
        return field_value < target_value

    elif operator == "in_list":
        if isinstance(target_value, list):
            return field_value in target_value
        return False

    elif operator == "matches_any":
        # Check if any keyword matches
        if isinstance(target_value, list) and isinstance(field_value, str):
            return any(kw.lower() in field_value.lower() for kw in target_value)
        return False

    return False
```

- [ ] **Step 5: Create engine.py**

```python
# backend/rules/engine.py
from models import (
    Rule, ValidationResult, ValidationStatus,
    ValidationIssue, IssueSeverity, SubstitutionSuggestion
)
from .conditions import evaluate_condition, get_nested_value


class RulesEngine:
    def __init__(self, rules: list[Rule] = None):
        self.rules = sorted(rules or [], key=lambda r: r.priority, reverse=True)

    def evaluate(self, context: dict) -> ValidationResult:
        """Evaluate all rules against the given context"""
        issues: list[ValidationIssue] = []
        substitutions: list[SubstitutionSuggestion] = []
        halted_by: str | None = None

        for rule in self.rules:
            if not rule.active:
                continue

            # Check if all conditions match
            all_conditions_match = all(
                evaluate_condition(cond, context)
                for cond in rule.conditions
            )

            if all_conditions_match:
                # Execute actions
                for action in rule.actions:
                    action_result = self._execute_action(action, context, rule)

                    if action_result.get("issues"):
                        issues.extend(action_result["issues"])

                    if action_result.get("substitutions"):
                        substitutions.extend(action_result["substitutions"])

                    # Critical block actions halt processing
                    if action.action_type == "block" and action_result.get("blocked"):
                        halted_by = rule.rule_id

        # Determine final status
        has_errors = any(i.severity == IssueSeverity.ERROR for i in issues)
        has_warnings = any(i.severity == IssueSeverity.WARNING for i in issues)

        if has_errors:
            status = ValidationStatus.FAILED
        elif has_warnings:
            status = ValidationStatus.WARNINGS
        else:
            status = ValidationStatus.PASSED

        return ValidationResult(
            status=status,
            issues=issues,
            substitutions=substitutions,
            halted_by=halted_by
        )

    def _execute_action(self, action, context: dict, rule: Rule) -> dict:
        """Execute a rule action and return results"""
        result = {"issues": [], "substitutions": [], "blocked": False}

        if action.action_type == "block":
            # Block items matching keywords
            keywords = action.params.get("keywords", [])
            items = get_nested_value(context, "order.items") or []

            for item in items:
                item_name = item.get("name", "").lower()
                if any(kw.lower() in item_name for kw in keywords):
                    result["issues"].append(ValidationIssue(
                        rule_id=rule.rule_id,
                        issue_type="blocked_item",
                        severity=IssueSeverity.ERROR,
                        message=f"{item.get('name')} blocked due to {rule.name}",
                        item_id=item.get("item_id")
                    ))
                    result["blocked"] = True

                    # Suggest substitution if allowed
                    if item.get("substitution_ok", False):
                        result["substitutions"].append(SubstitutionSuggestion(
                            original_item_id=item.get("item_id"),
                            original_item_name=item.get("name"),
                            suggested_item_name=self._get_substitution(item, keywords),
                            reason="allergy_safe_alternative"
                        ))

        elif action.action_type == "warn":
            keywords = action.params.get("flag_keywords", [])
            items = get_nested_value(context, "order.items") or []

            for item in items:
                item_name = item.get("name", "").lower()
                if any(kw.lower() in item_name for kw in keywords):
                    result["issues"].append(ValidationIssue(
                        rule_id=rule.rule_id,
                        issue_type="dietary_warning",
                        severity=IssueSeverity.WARNING,
                        message=f"{item.get('name')} may conflict with dietary preferences",
                        item_id=item.get("item_id")
                    ))

        elif action.action_type == "limit":
            max_qty = action.params.get("max_per_item", float("inf"))
            items = get_nested_value(context, "order.items") or []

            for item in items:
                if item.get("quantity", 0) > max_qty:
                    result["issues"].append(ValidationIssue(
                        rule_id=rule.rule_id,
                        issue_type="quantity_exceeded",
                        severity=IssueSeverity.ERROR,
                        message=f"{item.get('name')} quantity ({item.get('quantity')}) exceeds limit ({max_qty})",
                        item_id=item.get("item_id"),
                        details={"max_allowed": max_qty}
                    ))

        return result

    def _get_substitution(self, item: dict, blocked_keywords: list) -> str:
        """Simple substitution logic - can be expanded"""
        name = item.get("name", "").lower()

        # Common substitutions
        substitutions = {
            "peanut butter": "Almond Butter",
            "peanut": "Sunflower Seeds",
            "shrimp": "Chicken Breast",
            "crab": "Imitation Crab (check ingredients)",
        }

        for keyword, sub in substitutions.items():
            if keyword in name:
                return sub

        return "Please contact customer for alternative"
```

- [ ] **Step 6: Run tests**

```bash
pytest tests/test_rules_engine.py -v
```
Expected: All PASS

- [ ] **Step 7: Commit**

```bash
git add .
git commit -m "feat: add rules engine with condition evaluation"
```

---

### Task 7: Create Default Rules

**Files:**
- Create: `backend/rules/defaults.py`
- Create: `backend/rules/actions.py`

- [ ] **Step 1: Create actions.py**

```python
# backend/rules/actions.py
from models import RuleAction, ValidationIssue, SubstitutionSuggestion, IssueSeverity

# Action execution is handled in engine.py
# This file provides action type constants and helpers

ACTION_BLOCK = "block"
ACTION_WARN = "warn"
ACTION_SUBSTITUTE = "substitute"
ACTION_LIMIT = "limit"
ACTION_VALIDATE = "validate"
ACTION_FLAG = "flag"
```

- [ ] **Step 2: Create defaults.py with pre-configured rules**

```python
# backend/rules/defaults.py
from models import Rule, RuleCondition, RuleAction, RuleType


def get_default_rules() -> list[Rule]:
    """Return pre-configured default rules for the system"""
    return [
        # Allergy Rules
        Rule(
            rule_id="rule_allergy_peanut",
            name="Peanut Allergy Protection",
            description="Block items containing peanuts for allergic customers",
            rule_type=RuleType.ALLERGY_EXCLUSION,
            priority=100,
            conditions=[
                RuleCondition(field="customer.allergies", operator="contains", value="peanuts")
            ],
            actions=[
                RuleAction(
                    action_type="block",
                    target="items",
                    params={"keywords": ["peanut", "groundnut", "arachis"]}
                )
            ]
        ),
        Rule(
            rule_id="rule_allergy_shellfish",
            name="Shellfish Allergy Protection",
            description="Block shellfish items for allergic customers",
            rule_type=RuleType.ALLERGY_EXCLUSION,
            priority=100,
            conditions=[
                RuleCondition(field="customer.allergies", operator="contains", value="shellfish")
            ],
            actions=[
                RuleAction(
                    action_type="block",
                    target="items",
                    params={"keywords": ["shrimp", "crab", "lobster", "clam", "mussel", "oyster"]}
                )
            ]
        ),
        Rule(
            rule_id="rule_allergy_dairy",
            name="Dairy Allergy Protection",
            description="Block dairy items for allergic customers",
            rule_type=RuleType.ALLERGY_EXCLUSION,
            priority=100,
            conditions=[
                RuleCondition(field="customer.allergies", operator="contains", value="dairy")
            ],
            actions=[
                RuleAction(
                    action_type="block",
                    target="items",
                    params={"keywords": ["milk", "cheese", "yogurt", "butter", "cream"]}
                )
            ]
        ),

        # Quantity Limits
        Rule(
            rule_id="rule_qty_protein",
            name="Protein Quantity Limit",
            description="Limit protein items to 10 lbs per order",
            rule_type=RuleType.QUANTITY_LIMIT,
            priority=50,
            conditions=[
                RuleCondition(field="item.category", operator="equals", value="protein")
            ],
            actions=[
                RuleAction(
                    action_type="limit",
                    target="item.quantity",
                    params={"max_per_item": 10, "unit": "lb"}
                )
            ]
        ),

        # Dietary Flags
        Rule(
            rule_id="rule_low_sodium",
            name="Low-Sodium Diet Warning",
            description="Warn about high-sodium items for low-sodium diet",
            rule_type=RuleType.DIETARY_FLAG,
            priority=40,
            conditions=[
                RuleCondition(field="customer.dietary_preferences", operator="contains", value="low-sodium")
            ],
            actions=[
                RuleAction(
                    action_type="warn",
                    target="items",
                    params={"flag_keywords": ["salted", "cured", "smoked", "brined", "pickled"]}
                )
            ]
        ),
    ]
```

- [ ] **Step 3: Update rules/__init__.py**

```python
# backend/rules/__init__.py
from .engine import RulesEngine
from .conditions import evaluate_condition
from .actions import ACTION_BLOCK, ACTION_WARN, ACTION_LIMIT
from .defaults import get_default_rules

__all__ = [
    "RulesEngine",
    "evaluate_condition",
    "get_default_rules",
    "ACTION_BLOCK",
    "ACTION_WARN",
    "ACTION_LIMIT"
]
```

- [ ] **Step 4: Add test for default rules**

```python
# backend/tests/test_rules_engine.py (append)

from rules.defaults import get_default_rules


def test_default_rules_loaded():
    rules = get_default_rules()
    assert len(rules) >= 5

    # Check peanut rule exists
    peanut_rule = next((r for r in rules if "peanut" in r.rule_id), None)
    assert peanut_rule is not None
    assert peanut_rule.priority == 100


def test_engine_with_default_rules(sample_customer, sample_order_with_allergy_conflict):
    rules = get_default_rules()
    engine = RulesEngine(rules=rules)

    context = {
        "customer": sample_customer.model_dump(),
        "order": sample_order_with_allergy_conflict.model_dump()
    }

    result = engine.evaluate(context)

    # Should fail due to peanut allergy
    assert result.status == ValidationStatus.FAILED
    assert any("Peanut Butter" in i.message for i in result.issues)
```

- [ ] **Step 5: Run all rules tests**

```bash
pytest tests/test_rules_engine.py -v
```
Expected: All PASS

- [ ] **Step 6: Commit**

```bash
git add .
git commit -m "feat: add default rules (allergies, quantity limits, dietary flags)"
```

---

## End of Chunk 2

Chunk 2 completes the Firebase service and rules engine. The validation logic is now ready for the pipeline stages in Chunk 3.

---

## Chunk 3: Pipeline Stages & Transformers

### Task 8: Create Pipeline Ingest Stage

**Files:**
- Create: `backend/pipeline/__init__.py`
- Create: `backend/pipeline/ingest.py`
- Create: `backend/tests/test_pipeline.py`

- [ ] **Step 1: Write failing test for ingest**

```python
# backend/tests/test_pipeline.py
import pytest
from pipeline.ingest import IngestStage
from models import GroceryList, Item, DeliveryWindow, Customer, Address
from datetime import date, time


@pytest.fixture
def sample_grocery_list():
    return GroceryList(
        grocery_list_id="gl_test_001",
        customer_id="cust_test_001",
        items=[
            Item(item_id="i1", name="Salmon", category="protein", quantity=2, unit="lb"),
            Item(item_id="i2", name="Broccoli", category="produce", quantity=1, unit="bunch"),
        ],
        delivery_window=DeliveryWindow(
            date=date(2025, 3, 28),
            time_start=time(14, 0),
            time_end=time(18, 0)
        )
    )


def test_ingest_creates_order(sample_grocery_list):
    stage = IngestStage()
    order = stage.process(sample_grocery_list)

    assert order.order_id.startswith("ord_")
    assert order.status.value == "pending"
    assert order.grocery_list_id == sample_grocery_list.grocery_list_id
    assert len(order.items) == 2
```

- [ ] **Step 2: Create pipeline/__init__.py**

```python
# backend/pipeline/__init__.py
from .ingest import IngestStage
from .validate import ValidateStage
from .transform import TransformStage
from .export import ExportStage

__all__ = ["IngestStage", "ValidateStage", "TransformStage", "ExportStage"]
```

- [ ] **Step 3: Create ingest.py**

```python
# backend/pipeline/ingest.py
from models import GroceryList, Order, OrderStatus
from datetime import datetime
import uuid


class IngestStage:
    """Stage 1: Receive grocery lists and create order records"""

    def process(self, grocery_list: GroceryList) -> Order:
        """Convert a grocery list into a pending order"""
        order_id = f"ord_{uuid.uuid4().hex[:12]}"

        order = Order(
            order_id=order_id,
            grocery_list_id=grocery_list.grocery_list_id,
            customer_id=grocery_list.customer_id,
            status=OrderStatus.PENDING,
            items=grocery_list.items,
            delivery_window=grocery_list.delivery_window,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        return order

    def process_batch(self, grocery_lists: list[GroceryList]) -> list[Order]:
        """Process multiple grocery lists"""
        return [self.process(gl) for gl in grocery_lists]
```

- [ ] **Step 4: Run test**

```bash
pytest tests/test_pipeline.py::test_ingest_creates_order -v
```
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add .
git commit -m "feat: add pipeline ingest stage"
```

---

### Task 9: Create Pipeline Validate Stage

**Files:**
- Create: `backend/pipeline/validate.py`
- Modify: `backend/tests/test_pipeline.py`

- [ ] **Step 1: Write failing test for validate**

```python
# backend/tests/test_pipeline.py (append)

from pipeline.validate import ValidateStage
from models import Order, OrderStatus, ValidationStatus


def test_validate_passes_clean_order(sample_order, sample_customer):
    stage = ValidateStage()
    result = stage.process(sample_order, sample_customer)

    assert result.status == ValidationStatus.PASSED
    assert len(result.issues) == 0


def test_validate_catches_allergy_conflict(sample_order_with_allergy_conflict, sample_customer):
    stage = ValidateStage()
    result = stage.process(sample_order_with_allergy_conflict, sample_customer)

    assert result.status == ValidationStatus.FAILED
    assert len(result.issues) > 0
    assert any("peanut" in i.message.lower() for i in result.issues)
```

- [ ] **Step 2: Create validate.py**

```python
# backend/pipeline/validate.py
from models import Order, Customer, ValidationResult, ValidationStatus, OrderStatus
from rules import RulesEngine, get_default_rules


class ValidateStage:
    """Stage 2: Validate orders against business rules"""

    def __init__(self, rules: list = None):
        self.rules = rules or get_default_rules()
        self.engine = RulesEngine(rules=self.rules)

    def process(self, order: Order, customer: Customer) -> ValidationResult:
        """Validate an order against all active rules"""
        context = {
            "order": order.model_dump(),
            "customer": customer.model_dump()
        }

        result = self.engine.evaluate(context)
        return result

    def update_order_status(self, order: Order, result: ValidationResult) -> Order:
        """Update order status based on validation result"""
        if result.status == ValidationStatus.PASSED:
            order.status = OrderStatus.VALIDATED
        elif result.status == ValidationStatus.WARNINGS:
            order.status = OrderStatus.VALIDATED  # Proceed with warnings
        else:
            order.status = OrderStatus.EXCEPTION

        order.validation_result = result.model_dump()
        return order
```

- [ ] **Step 3: Run tests**

```bash
pytest tests/test_pipeline.py -v
```
Expected: All PASS

- [ ] **Step 4: Commit**

```bash
git add .
git commit -m "feat: add pipeline validate stage with rules engine"
```

---

### Task 10: Create Transformers

**Files:**
- Create: `backend/transformers/__init__.py`
- Create: `backend/transformers/vendor_feed.py`
- Create: `backend/transformers/picklist.py`
- Create: `backend/transformers/manifest.py`
- Create: `backend/tests/test_transformers.py`

- [ ] **Step 1: Write failing test for vendor feed transformer**

```python
# backend/tests/test_transformers.py
import pytest
from transformers.vendor_feed import VendorFeedTransformer
from models import Order, VendorFeed
from datetime import date


def test_vendor_feed_generation(sample_order):
    transformer = VendorFeedTransformer()
    feeds = transformer.transform([sample_order])

    assert len(feeds) > 0
    assert all(isinstance(f, VendorFeed) for f in feeds)
    assert feeds[0].feed_id.startswith("vsf_")
```

- [ ] **Step 2: Create transformers/__init__.py**

```python
# backend/transformers/__init__.py
from .vendor_feed import VendorFeedTransformer
from .picklist import PickListTransformer
from .manifest import ManifestTransformer
from .csv_writer import CSVWriter

__all__ = ["VendorFeedTransformer", "PickListTransformer", "ManifestTransformer", "CSVWriter"]
```

- [ ] **Step 3: Create vendor_feed.py**

```python
# backend/transformers/vendor_feed.py
from models import Order, VendorFeed, VendorFeedItem
from datetime import datetime, timedelta
import uuid


# Simple vendor mapping by category
VENDOR_MAPPING = {
    "protein": {"vendor_id": "vendor_101", "vendor_name": "Ocean Fresh Seafood"},
    "produce": {"vendor_id": "vendor_102", "vendor_name": "Bay Area Produce Co"},
    "dairy": {"vendor_id": "vendor_103", "vendor_name": "Local Dairy Farm"},
    "bakery": {"vendor_id": "vendor_104", "vendor_name": "Artisan Bakery"},
    "pantry": {"vendor_id": "vendor_105", "vendor_name": "Whole Grains Direct"},
}

DEFAULT_VENDOR = {"vendor_id": "vendor_100", "vendor_name": "General Supplier"}

# Simple SKU and price mapping
ITEM_CATALOG = {
    "salmon": {"sku": "SAL-WC-1LB", "unit_price": 12.99},
    "broccoli": {"sku": "BRC-ORG-1BN", "unit_price": 2.99},
    "milk": {"sku": "MLK-WHL-1GL", "unit_price": 4.49},
    "bread": {"sku": "BRD-WW-1LF", "unit_price": 3.99},
}

DEFAULT_CATALOG = {"sku": "GEN-ITEM", "unit_price": 5.00}


class VendorFeedTransformer:
    """Transform orders into vendor sourcing feeds"""

    def transform(self, orders: list[Order]) -> list[VendorFeed]:
        """Group items by vendor and create feeds"""
        # Group items by vendor
        vendor_items: dict[str, list[tuple[Order, dict]]] = {}

        for order in orders:
            for item in order.items:
                vendor_info = VENDOR_MAPPING.get(item.category, DEFAULT_VENDOR)
                vendor_id = vendor_info["vendor_id"]

                if vendor_id not in vendor_items:
                    vendor_items[vendor_id] = []

                vendor_items[vendor_id].append((order, item.model_dump()))

        # Create feeds
        feeds = []
        for vendor_id, items_data in vendor_items.items():
            vendor_info = next(
                (v for v in VENDOR_MAPPING.values() if v["vendor_id"] == vendor_id),
                DEFAULT_VENDOR
            )

            feed_items = []
            for order, item in items_data:
                item_name_lower = item["name"].lower()
                catalog_info = next(
                    (v for k, v in ITEM_CATALOG.items() if k in item_name_lower),
                    DEFAULT_CATALOG
                )

                feed_items.append(VendorFeedItem(
                    order_id=order.order_id,
                    sku=catalog_info["sku"],
                    name=item["name"],
                    quantity=item["quantity"],
                    unit=item["unit"],
                    unit_price=catalog_info["unit_price"]
                ))

            feeds.append(VendorFeed(
                feed_id=f"vsf_{uuid.uuid4().hex[:8]}",
                vendor_id=vendor_id,
                vendor_name=vendor_info["vendor_name"],
                items=feed_items,
                requested_delivery=(datetime.now() + timedelta(days=1)).date()
            ))

        return feeds
```

- [ ] **Step 4: Create picklist.py**

```python
# backend/transformers/picklist.py
from models import Order, Customer, PickList, PickListOrder, PickListItem
from datetime import datetime
import uuid


# Simple bin location mapping
BIN_LOCATIONS = {
    "protein": "A",
    "produce": "B",
    "dairy": "C",
    "bakery": "D",
    "pantry": "E",
}


class PickListTransformer:
    """Transform orders into pick/pack lists"""

    def transform(self, orders: list[Order], customers: dict[str, Customer]) -> PickList:
        """Create a pick list from validated orders"""
        picklist_orders = []

        for priority, order in enumerate(orders, 1):
            customer = customers.get(order.customer_id)
            customer_name = customer.name if customer else "Unknown"
            allergies = customer.allergies if customer else []

            items = []
            for idx, item in enumerate(order.items):
                bin_prefix = BIN_LOCATIONS.get(item.category, "Z")
                bin_location = f"{bin_prefix}-{(idx + 1):02d}-{priority}"

                items.append(PickListItem(
                    bin_location=bin_location,
                    sku=f"{item.name[:3].upper()}-{item.item_id}",
                    name=item.name,
                    quantity=item.quantity,
                    unit=item.unit
                ))

            picklist_orders.append(PickListOrder(
                order_id=order.order_id,
                customer_name=customer_name,
                priority=priority,
                items=items,
                special_instructions=None,
                allergy_alerts=allergies
            ))

        return PickList(
            picklist_id=f"pkl_{uuid.uuid4().hex[:8]}",
            warehouse="CCD Fulfillment Center",
            orders=picklist_orders
        )
```

- [ ] **Step 5: Create manifest.py**

```python
# backend/transformers/manifest.py
from models import Order, Customer, Manifest, ManifestStop
from datetime import datetime
import uuid


class ManifestTransformer:
    """Transform orders into delivery manifests"""

    def transform(self, orders: list[Order], customers: dict[str, Customer]) -> Manifest:
        """Create a delivery manifest from packed orders"""
        stops = []

        for stop_num, order in enumerate(orders, 1):
            customer = customers.get(order.customer_id)

            if customer:
                address = f"{customer.delivery_address.street}, {customer.delivery_address.city}, {customer.delivery_address.state} {customer.delivery_address.zip}"
                customer_name = customer.name
                phone = customer.contact_phone
            else:
                address = "Address not found"
                customer_name = "Unknown"
                phone = None

            delivery_window = f"{order.delivery_window.time_start.strftime('%H:%M')}-{order.delivery_window.time_end.strftime('%H:%M')}"

            stops.append(ManifestStop(
                stop=stop_num,
                order_id=order.order_id,
                customer_name=customer_name,
                address=address,
                delivery_window=delivery_window,
                package_count=len(order.items),
                contact_phone=phone
            ))

        return Manifest(
            manifest_id=f"man_{uuid.uuid4().hex[:8]}",
            vehicle="Refrigerated Van #1",
            stops=stops
        )
```

- [ ] **Step 6: Add more transformer tests**

```python
# backend/tests/test_transformers.py (append)

from transformers.picklist import PickListTransformer
from transformers.manifest import ManifestTransformer
from models import PickList, Manifest


def test_picklist_generation(sample_order, sample_customer):
    transformer = PickListTransformer()
    customers = {sample_customer.customer_id: sample_customer}

    picklist = transformer.transform([sample_order], customers)

    assert isinstance(picklist, PickList)
    assert picklist.picklist_id.startswith("pkl_")
    assert len(picklist.orders) == 1
    assert picklist.orders[0].customer_name == sample_customer.name


def test_manifest_generation(sample_order, sample_customer):
    transformer = ManifestTransformer()
    customers = {sample_customer.customer_id: sample_customer}

    manifest = transformer.transform([sample_order], customers)

    assert isinstance(manifest, Manifest)
    assert manifest.manifest_id.startswith("man_")
    assert len(manifest.stops) == 1
    assert manifest.stops[0].stop == 1
```

- [ ] **Step 7: Run all transformer tests**

```bash
pytest tests/test_transformers.py -v
```
Expected: All PASS

- [ ] **Step 8: Commit**

```bash
git add .
git commit -m "feat: add transformers (vendor feed, picklist, manifest)"
```

---

### Task 11: Create CSV Writer & Export Stage

**Files:**
- Create: `backend/transformers/csv_writer.py`
- Create: `backend/pipeline/transform.py`
- Create: `backend/pipeline/export.py`

- [ ] **Step 1: Create csv_writer.py**

```python
# backend/transformers/csv_writer.py
import csv
import io
from models import VendorFeed, PickList, Manifest


class CSVWriter:
    """Convert export models to CSV format"""

    @staticmethod
    def vendor_feed_to_csv(feed: VendorFeed) -> str:
        output = io.StringIO()
        writer = csv.writer(output)

        # Header
        writer.writerow([
            "feed_id", "vendor_id", "vendor_name", "order_id",
            "sku", "item_name", "quantity", "unit",
            "unit_price", "total_price", "requested_delivery"
        ])

        # Data
        for item in feed.items:
            writer.writerow([
                feed.feed_id, feed.vendor_id, feed.vendor_name,
                item.order_id, item.sku, item.name,
                item.quantity, item.unit, item.unit_price,
                item.total_price, feed.requested_delivery.isoformat()
            ])

        return output.getvalue()

    @staticmethod
    def picklist_to_csv(picklist: PickList) -> str:
        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow([
            "picklist_id", "order_id", "customer_name", "priority",
            "bin_location", "sku", "item_name", "quantity", "unit",
            "allergy_alerts"
        ])

        for order in picklist.orders:
            for item in order.items:
                writer.writerow([
                    picklist.picklist_id, order.order_id, order.customer_name,
                    order.priority, item.bin_location, item.sku,
                    item.name, item.quantity, item.unit,
                    ";".join(order.allergy_alerts)
                ])

        return output.getvalue()

    @staticmethod
    def manifest_to_csv(manifest: Manifest) -> str:
        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow([
            "manifest_id", "vehicle", "stop", "order_id",
            "customer_name", "address", "delivery_window",
            "package_count", "contact_phone"
        ])

        for stop in manifest.stops:
            writer.writerow([
                manifest.manifest_id, manifest.vehicle, stop.stop,
                stop.order_id, stop.customer_name, stop.address,
                stop.delivery_window, stop.package_count, stop.contact_phone or ""
            ])

        return output.getvalue()
```

- [ ] **Step 2: Create transform.py**

```python
# backend/pipeline/transform.py
from models import Order, Customer, VendorFeed, PickList, Manifest, OrderStatus
from transformers import VendorFeedTransformer, PickListTransformer, ManifestTransformer


class TransformStage:
    """Stage 3: Transform validated orders into operational outputs"""

    def __init__(self):
        self.vendor_transformer = VendorFeedTransformer()
        self.picklist_transformer = PickListTransformer()
        self.manifest_transformer = ManifestTransformer()

    def process(
        self,
        orders: list[Order],
        customers: dict[str, Customer]
    ) -> dict:
        """Transform orders into all output types"""
        # Filter to only validated orders
        valid_orders = [o for o in orders if o.status == OrderStatus.VALIDATED]

        if not valid_orders:
            return {"vendor_feeds": [], "picklist": None, "manifest": None}

        vendor_feeds = self.vendor_transformer.transform(valid_orders)
        picklist = self.picklist_transformer.transform(valid_orders, customers)
        manifest = self.manifest_transformer.transform(valid_orders, customers)

        return {
            "vendor_feeds": vendor_feeds,
            "picklist": picklist,
            "manifest": manifest
        }
```

- [ ] **Step 3: Create export.py**

```python
# backend/pipeline/export.py
from models import VendorFeed, PickList, Manifest
from transformers import CSVWriter
from datetime import datetime
import uuid


class ExportStage:
    """Stage 4: Generate downloadable files"""

    def __init__(self):
        self.csv_writer = CSVWriter()

    def export_vendor_feed(self, feed: VendorFeed, format: str = "json") -> dict:
        """Export vendor feed to specified format"""
        export_id = f"exp_{uuid.uuid4().hex[:8]}"

        if format == "csv":
            content = self.csv_writer.vendor_feed_to_csv(feed)
            filename = f"vendor_feed_{feed.vendor_id}_{datetime.now().strftime('%Y%m%d')}.csv"
        else:
            content = feed.model_dump_json(indent=2)
            filename = f"vendor_feed_{feed.vendor_id}_{datetime.now().strftime('%Y%m%d')}.json"

        return {
            "export_id": export_id,
            "type": "vendor_feed",
            "format": format,
            "filename": filename,
            "content": content,
            "generated_at": datetime.utcnow().isoformat()
        }

    def export_picklist(self, picklist: PickList, format: str = "json") -> dict:
        export_id = f"exp_{uuid.uuid4().hex[:8]}"

        if format == "csv":
            content = self.csv_writer.picklist_to_csv(picklist)
            filename = f"picklist_{datetime.now().strftime('%Y%m%d')}.csv"
        else:
            content = picklist.model_dump_json(indent=2)
            filename = f"picklist_{datetime.now().strftime('%Y%m%d')}.json"

        return {
            "export_id": export_id,
            "type": "picklist",
            "format": format,
            "filename": filename,
            "content": content,
            "generated_at": datetime.utcnow().isoformat()
        }

    def export_manifest(self, manifest: Manifest, format: str = "json") -> dict:
        export_id = f"exp_{uuid.uuid4().hex[:8]}"

        if format == "csv":
            content = self.csv_writer.manifest_to_csv(manifest)
            filename = f"manifest_{datetime.now().strftime('%Y%m%d')}.csv"
        else:
            content = manifest.model_dump_json(indent=2)
            filename = f"manifest_{datetime.now().strftime('%Y%m%d')}.json"

        return {
            "export_id": export_id,
            "type": "manifest",
            "format": format,
            "filename": filename,
            "content": content,
            "generated_at": datetime.utcnow().isoformat()
        }
```

- [ ] **Step 4: Run all pipeline tests**

```bash
pytest tests/ -v
```
Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add .
git commit -m "feat: add transform and export pipeline stages with CSV support"
```

---

## End of Chunk 3

Chunk 3 completes all pipeline stages and transformers. The backend logic is now ready for API routes in Chunk 4.

---

## Chunk 4: API Routes

### Task 12: Create Orders API

**Files:**
- Create: `backend/api/__init__.py`
- Create: `backend/api/orders.py`
- Modify: `backend/main.py`

- [ ] **Step 1: Create api/__init__.py**

```python
# backend/api/__init__.py
from fastapi import APIRouter

from .orders import router as orders_router
from .exports import router as exports_router
from .rules import router as rules_router
from .status import router as status_router
from .mock import router as mock_router

api_router = APIRouter()

api_router.include_router(orders_router, prefix="/orders", tags=["Orders"])
api_router.include_router(exports_router, prefix="/exports", tags=["Exports"])
api_router.include_router(rules_router, prefix="/rules", tags=["Rules"])
api_router.include_router(status_router, prefix="/status", tags=["Status"])
api_router.include_router(mock_router, prefix="/mock", tags=["Mock Data"])
```

- [ ] **Step 2: Create orders.py**

```python
# backend/api/orders.py
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from models import GroceryList, Order, Customer, OrderStatus
from pipeline import IngestStage, ValidateStage
from services import get_firebase
from datetime import datetime

router = APIRouter()


class CreateOrderRequest(BaseModel):
    grocery_list: GroceryList
    customer: Customer


class OrderResponse(BaseModel):
    order_id: str
    status: str
    message: str


@router.post("/", response_model=OrderResponse)
async def create_order(request: CreateOrderRequest, background_tasks: BackgroundTasks):
    """Create a new order from a grocery list"""
    firebase = get_firebase()

    # Ingest stage
    ingest = IngestStage()
    order = ingest.process(request.grocery_list)

    # Store customer if not exists
    await firebase.create_customer(request.customer.model_dump())

    # Store order
    await firebase.create_order(order.model_dump())

    # Schedule validation in background
    background_tasks.add_task(validate_order_background, order.order_id)

    return OrderResponse(
        order_id=order.order_id,
        status=order.status.value,
        message="Order created, validation in progress"
    )


async def validate_order_background(order_id: str):
    """Background task to validate order"""
    firebase = get_firebase()

    order_data = await firebase.get_order(order_id)
    if not order_data:
        return

    customer_data = await firebase.get_customer(order_data["customer_id"])
    if not customer_data:
        return

    order = Order(**order_data)
    customer = Customer(**customer_data)

    validate = ValidateStage()
    result = validate.process(order, customer)
    order = validate.update_order_status(order, result)

    await firebase.update_order(order_id, {
        "status": order.status.value,
        "validation_result": result.model_dump(),
        "updated_at": datetime.utcnow().isoformat()
    })


@router.get("/{order_id}")
async def get_order(order_id: str):
    """Get order details"""
    firebase = get_firebase()
    order = await firebase.get_order(order_id)

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return order


@router.get("/")
async def list_orders(status: str | None = None, limit: int = 50):
    """List orders with optional status filter"""
    firebase = get_firebase()
    orders = await firebase.list_orders(status=status, limit=limit)
    return {"orders": orders, "count": len(orders)}
```

- [ ] **Step 3: Update main.py to include routers**

```python
# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import get_settings
from api import api_router

settings = get_settings()

app = FastAPI(
    title="CCD-HealthLink Routing API",
    description="Grocery fulfillment routing service",
    version="0.1.0",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix=settings.api_prefix)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "environment": settings.environment}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=settings.debug)
```

- [ ] **Step 4: Commit**

```bash
git add .
git commit -m "feat: add orders API endpoints"
```

---

### Task 13: Create Exports API

**Files:**
- Create: `backend/api/exports.py`

- [ ] **Step 1: Create exports.py**

```python
# backend/api/exports.py
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import PlainTextResponse
from models import Order, Customer, OrderStatus
from pipeline import TransformStage, ExportStage
from services import get_firebase
from datetime import date

router = APIRouter()


@router.get("/")
async def list_exports():
    """List all available export types"""
    return {
        "exports": [
            {"type": "vendor_feeds", "formats": ["json", "csv"]},
            {"type": "picklists", "formats": ["json", "csv"]},
            {"type": "manifests", "formats": ["json", "csv"]}
        ]
    }


@router.get("/vendor-feeds")
async def get_vendor_feeds(
    target_date: date | None = Query(None, alias="date"),
    format: str = Query("json", regex="^(json|csv)$")
):
    """Get vendor feeds for a specific date"""
    firebase = get_firebase()

    # Get validated orders
    orders_data = await firebase.list_orders(status=OrderStatus.VALIDATED.value)

    if not orders_data:
        return {"vendor_feeds": [], "message": "No validated orders found"}

    orders = [Order(**o) for o in orders_data]

    # Get customers
    customer_ids = set(o.customer_id for o in orders)
    customers = {}
    for cid in customer_ids:
        c = await firebase.get_customer(cid)
        if c:
            customers[cid] = Customer(**c)

    # Transform
    transform = TransformStage()
    result = transform.process(orders, customers)

    # Export
    export = ExportStage()

    if format == "csv":
        csv_outputs = []
        for feed in result["vendor_feeds"]:
            exp = export.export_vendor_feed(feed, format="csv")
            csv_outputs.append(exp)
        return {"vendor_feeds": csv_outputs}
    else:
        return {"vendor_feeds": [f.model_dump() for f in result["vendor_feeds"]]}


@router.get("/vendor-feeds/download")
async def download_vendor_feed(
    vendor_id: str | None = None,
    format: str = Query("csv", regex="^(json|csv)$")
):
    """Download vendor feed as file"""
    firebase = get_firebase()
    orders_data = await firebase.list_orders(status=OrderStatus.VALIDATED.value)

    if not orders_data:
        raise HTTPException(status_code=404, detail="No validated orders found")

    orders = [Order(**o) for o in orders_data]
    customers = {}
    for o in orders:
        c = await firebase.get_customer(o.customer_id)
        if c:
            customers[o.customer_id] = Customer(**c)

    transform = TransformStage()
    result = transform.process(orders, customers)

    export = ExportStage()

    for feed in result["vendor_feeds"]:
        if vendor_id is None or feed.vendor_id == vendor_id:
            exp = export.export_vendor_feed(feed, format=format)
            media_type = "text/csv" if format == "csv" else "application/json"
            return PlainTextResponse(
                content=exp["content"],
                media_type=media_type,
                headers={"Content-Disposition": f"attachment; filename={exp['filename']}"}
            )

    raise HTTPException(status_code=404, detail="Vendor feed not found")


@router.get("/picklists")
async def get_picklists(format: str = Query("json", regex="^(json|csv)$")):
    """Get pick/pack lists"""
    firebase = get_firebase()
    orders_data = await firebase.list_orders(status=OrderStatus.VALIDATED.value)

    if not orders_data:
        return {"picklist": None, "message": "No validated orders found"}

    orders = [Order(**o) for o in orders_data]
    customers = {}
    for o in orders:
        c = await firebase.get_customer(o.customer_id)
        if c:
            customers[o.customer_id] = Customer(**c)

    transform = TransformStage()
    result = transform.process(orders, customers)

    if result["picklist"] is None:
        return {"picklist": None}

    export = ExportStage()
    exp = export.export_picklist(result["picklist"], format=format)

    if format == "csv":
        return {"picklist": exp}
    else:
        return {"picklist": result["picklist"].model_dump()}


@router.get("/manifests")
async def get_manifests(format: str = Query("json", regex="^(json|csv)$")):
    """Get delivery manifests"""
    firebase = get_firebase()
    orders_data = await firebase.list_orders(status=OrderStatus.VALIDATED.value)

    if not orders_data:
        return {"manifest": None, "message": "No validated orders found"}

    orders = [Order(**o) for o in orders_data]
    customers = {}
    for o in orders:
        c = await firebase.get_customer(o.customer_id)
        if c:
            customers[o.customer_id] = Customer(**c)

    transform = TransformStage()
    result = transform.process(orders, customers)

    if result["manifest"] is None:
        return {"manifest": None}

    export = ExportStage()
    exp = export.export_manifest(result["manifest"], format=format)

    if format == "csv":
        return {"manifest": exp}
    else:
        return {"manifest": result["manifest"].model_dump()}
```

- [ ] **Step 2: Commit**

```bash
git add .
git commit -m "feat: add exports API with CSV download support"
```

---

### Task 14: Create Status & Rules APIs

**Files:**
- Create: `backend/api/status.py`
- Create: `backend/api/rules.py`
- Create: `backend/api/mock.py`

- [ ] **Step 1: Create status.py**

```python
# backend/api/status.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from models import StatusEvent, OrderStatus
from services import get_firebase
from datetime import datetime
import uuid

router = APIRouter()


class UpdateStatusRequest(BaseModel):
    status: str
    updated_by: str
    notes: str | None = None


@router.put("/orders/{order_id}")
async def update_order_status(order_id: str, request: UpdateStatusRequest):
    """Update order status (used by dashboard)"""
    firebase = get_firebase()

    order = await firebase.get_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    previous_status = order.get("status")

    # Validate status transition
    valid_statuses = [s.value for s in OrderStatus]
    if request.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")

    # Update order
    await firebase.update_order(order_id, {
        "status": request.status,
        "updated_at": datetime.utcnow().isoformat()
    })

    # Record status event
    event = StatusEvent(
        event_id=f"evt_{uuid.uuid4().hex[:12]}",
        order_id=order_id,
        status=request.status,
        previous_status=previous_status,
        updated_by=request.updated_by,
        notes=request.notes
    )
    await firebase.add_status_event(event.model_dump())

    return {
        "order_id": order_id,
        "previous_status": previous_status,
        "new_status": request.status,
        "updated_by": request.updated_by
    }


@router.get("/orders/{order_id}/history")
async def get_status_history(order_id: str):
    """Get status history for an order"""
    firebase = get_firebase()

    # Query status events for this order
    events = firebase.db.collection("status_events")\
        .where("order_id", "==", order_id)\
        .order_by("timestamp")\
        .stream()

    return {"order_id": order_id, "history": [e.to_dict() for e in events]}
```

- [ ] **Step 2: Create rules.py**

```python
# backend/api/rules.py
from fastapi import APIRouter, HTTPException
from models import Rule
from services import get_firebase
from rules import get_default_rules
from datetime import datetime

router = APIRouter()


@router.get("/")
async def list_rules():
    """List all rules"""
    firebase = get_firebase()
    rules = await firebase.get_active_rules()
    return {"rules": rules, "count": len(rules)}


@router.post("/")
async def create_rule(rule: Rule):
    """Create a new rule"""
    firebase = get_firebase()
    await firebase.create_rule(rule.model_dump())
    return {"rule_id": rule.rule_id, "message": "Rule created"}


@router.get("/{rule_id}")
async def get_rule(rule_id: str):
    """Get rule details"""
    firebase = get_firebase()
    rule = await firebase.get_rule(rule_id)

    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")

    return rule


@router.put("/{rule_id}")
async def update_rule(rule_id: str, rule: Rule):
    """Update a rule"""
    firebase = get_firebase()

    existing = await firebase.get_rule(rule_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Rule not found")

    rule_data = rule.model_dump()
    rule_data["updated_at"] = datetime.utcnow().isoformat()

    firebase.db.collection("rules").document(rule_id).update(rule_data)
    return {"rule_id": rule_id, "message": "Rule updated"}


@router.delete("/{rule_id}")
async def deactivate_rule(rule_id: str):
    """Deactivate a rule (soft delete)"""
    firebase = get_firebase()

    existing = await firebase.get_rule(rule_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Rule not found")

    firebase.db.collection("rules").document(rule_id).update({
        "active": False,
        "updated_at": datetime.utcnow().isoformat()
    })

    return {"rule_id": rule_id, "message": "Rule deactivated"}


@router.post("/seed")
async def seed_default_rules():
    """Seed database with default rules"""
    firebase = get_firebase()
    rules = get_default_rules()

    for rule in rules:
        await firebase.create_rule(rule.model_dump())

    return {"message": f"Seeded {len(rules)} default rules"}
```

- [ ] **Step 3: Create mock.py**

```python
# backend/api/mock.py
from fastapi import APIRouter, Query
from models import GroceryList, Item, DeliveryWindow, Customer, Address
from pipeline import IngestStage
from services import get_firebase
from datetime import date, time, datetime, timedelta
import random
import uuid

router = APIRouter()

# Sample data for mock generation
SAMPLE_ITEMS = [
    ("Salmon Fillet", "protein", "lb", 8.0, 15.0),
    ("Chicken Breast", "protein", "lb", 3.0, 8.0),
    ("Ground Beef", "protein", "lb", 2.0, 5.0),
    ("Broccoli", "produce", "bunch", 1.0, 3.0),
    ("Spinach", "produce", "bag", 1.0, 2.0),
    ("Carrots", "produce", "lb", 1.0, 3.0),
    ("Whole Milk", "dairy", "gallon", 1.0, 2.0),
    ("Greek Yogurt", "dairy", "container", 2.0, 4.0),
    ("Cheddar Cheese", "dairy", "lb", 0.5, 1.5),
    ("Whole Wheat Bread", "bakery", "loaf", 1.0, 2.0),
    ("Brown Rice", "pantry", "lb", 2.0, 5.0),
    ("Olive Oil", "pantry", "bottle", 1.0, 1.0),
]

SAMPLE_NAMES = ["Jane Doe", "John Smith", "Mary Johnson", "Bob Wilson", "Lisa Chen"]
SAMPLE_STREETS = ["123 Main St", "456 Oak Ave", "789 Pine Rd", "321 Elm Blvd"]
SAMPLE_ALLERGIES = [[], ["peanuts"], ["shellfish"], ["dairy"], ["peanuts", "shellfish"]]
SAMPLE_DIETS = [[], ["low-sodium"], ["heart-healthy"], ["low-sodium", "heart-healthy"]]


def generate_mock_customer() -> Customer:
    return Customer(
        customer_id=f"cust_{uuid.uuid4().hex[:8]}",
        name=random.choice(SAMPLE_NAMES),
        allergies=random.choice(SAMPLE_ALLERGIES),
        dietary_preferences=random.choice(SAMPLE_DIETS),
        delivery_address=Address(
            street=random.choice(SAMPLE_STREETS),
            city="Oakland",
            state="CA",
            zip=f"946{random.randint(10, 19)}"
        ),
        contact_phone=f"510-555-{random.randint(1000, 9999)}"
    )


def generate_mock_grocery_list(customer: Customer) -> GroceryList:
    num_items = random.randint(3, 8)
    selected_items = random.sample(SAMPLE_ITEMS, num_items)

    items = []
    for idx, (name, category, unit, min_qty, max_qty) in enumerate(selected_items):
        items.append(Item(
            item_id=f"item_{uuid.uuid4().hex[:6]}",
            name=name,
            category=category,
            quantity=round(random.uniform(min_qty, max_qty), 1),
            unit=unit,
            substitution_ok=random.choice([True, True, False])
        ))

    delivery_date = date.today() + timedelta(days=random.randint(1, 3))

    return GroceryList(
        grocery_list_id=f"gl_{uuid.uuid4().hex[:8]}",
        customer_id=customer.customer_id,
        items=items,
        delivery_window=DeliveryWindow(
            date=delivery_date,
            time_start=time(random.choice([10, 12, 14])),
            time_end=time(random.choice([14, 16, 18]))
        )
    )


@router.post("/generate")
async def generate_mock_orders(count: int = Query(default=5, ge=1, le=50)):
    """Generate mock orders for testing"""
    firebase = get_firebase()
    ingest = IngestStage()

    created_orders = []

    for _ in range(count):
        customer = generate_mock_customer()
        grocery_list = generate_mock_grocery_list(customer)

        # Store customer
        await firebase.create_customer(customer.model_dump())

        # Create order
        order = ingest.process(grocery_list)
        await firebase.create_order(order.model_dump())

        created_orders.append({
            "order_id": order.order_id,
            "customer_name": customer.name,
            "items_count": len(order.items)
        })

    return {
        "message": f"Generated {count} mock orders",
        "orders": created_orders
    }
```

- [ ] **Step 4: Commit**

```bash
git add .
git commit -m "feat: add status, rules, and mock data APIs"
```

---

## End of Chunk 4

Chunk 4 completes all backend API endpoints. The backend is now fully functional. Chunk 5 will add the React dashboard.

---

## Chunk 5: React Dashboard

### Task 15: Initialize Dashboard Project

**Files:**
- Create: `ccd-healthlink-routing/dashboard/package.json`
- Create: `ccd-healthlink-routing/dashboard/vite.config.ts`
- Create: `ccd-healthlink-routing/dashboard/index.html`
- Create: `ccd-healthlink-routing/dashboard/src/main.tsx`

- [ ] **Step 1: Create dashboard directory and package.json**

```bash
cd ccd-healthlink-routing
mkdir -p dashboard/src
cd dashboard
```

```json
// dashboard/package.json
{
  "name": "ccd-dashboard",
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.21.0",
    "@tanstack/react-query": "^5.17.0",
    "axios": "^1.6.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "@vitejs/plugin-react": "^4.2.0",
    "autoprefixer": "^10.4.0",
    "postcss": "^8.4.0",
    "tailwindcss": "^3.4.0",
    "typescript": "^5.3.0",
    "vite": "^5.0.0"
  }
}
```

- [ ] **Step 2: Create vite.config.ts**

```typescript
// dashboard/vite.config.ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
```

- [ ] **Step 3: Create index.html**

```html
<!-- dashboard/index.html -->
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>CCD Fulfillment Dashboard</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

- [ ] **Step 4: Create main.tsx**

```tsx
// dashboard/src/main.tsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter } from 'react-router-dom'
import App from './App'
import './index.css'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
      staleTime: 30000
    }
  }
})

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </QueryClientProvider>
  </React.StrictMode>
)
```

- [ ] **Step 5: Create Tailwind config**

```bash
npx tailwindcss init -p
```

```javascript
// dashboard/tailwind.config.js
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: { extend: {} },
  plugins: []
}
```

```css
/* dashboard/src/index.css */
@tailwind base;
@tailwind components;
@tailwind utilities;
```

- [ ] **Step 6: Install and verify**

```bash
npm install
npm run dev
# Verify: http://localhost:5173 loads
```

- [ ] **Step 7: Commit**

```bash
git add .
git commit -m "feat: initialize React dashboard with Vite and Tailwind"
```

---

### Task 16: Create Dashboard Types and API Service

**Files:**
- Create: `dashboard/src/types/index.ts`
- Create: `dashboard/src/services/api.ts`

- [ ] **Step 1: Create types/index.ts**

```typescript
// dashboard/src/types/index.ts
export interface Address {
  street: string
  city: string
  state: string
  zip: string
}

export interface Customer {
  customer_id: string
  name: string
  allergies: string[]
  dietary_preferences: string[]
  delivery_address: Address
  contact_phone?: string
}

export interface Item {
  item_id: string
  name: string
  category: string
  quantity: number
  unit: string
  notes?: string
  substitution_ok: boolean
}

export interface DeliveryWindow {
  date: string
  time_start: string
  time_end: string
}

export interface ValidationIssue {
  rule_id: string
  issue_type: string
  severity: 'error' | 'warning' | 'info'
  message: string
  item_id?: string
}

export interface Order {
  order_id: string
  grocery_list_id: string
  customer_id: string
  status: OrderStatus
  items: Item[]
  delivery_window: DeliveryWindow
  created_at: string
  updated_at: string
  validation_result?: {
    status: string
    issues: ValidationIssue[]
    substitutions: any[]
  }
}

export type OrderStatus =
  | 'pending'
  | 'validated'
  | 'sourcing'
  | 'packed'
  | 'out_for_delivery'
  | 'delivered'
  | 'exception'

export interface StatusCounts {
  pending: number
  validated: number
  sourcing: number
  packed: number
  out_for_delivery: number
  delivered: number
  exception: number
}
```

- [ ] **Step 2: Create services/api.ts**

```typescript
// dashboard/src/services/api.ts
import axios from 'axios'
import type { Order, OrderStatus } from '../types'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' }
})

export const ordersApi = {
  list: async (status?: OrderStatus) => {
    const params = status ? { status } : {}
    const { data } = await api.get<{ orders: Order[]; count: number }>('/orders', { params })
    return data
  },

  get: async (orderId: string) => {
    const { data } = await api.get<Order>(`/orders/${orderId}`)
    return data
  },

  updateStatus: async (orderId: string, status: OrderStatus, updatedBy: string, notes?: string) => {
    const { data } = await api.put(`/status/orders/${orderId}`, {
      status,
      updated_by: updatedBy,
      notes
    })
    return data
  }
}

export const exportsApi = {
  getVendorFeeds: async (format: 'json' | 'csv' = 'json') => {
    const { data } = await api.get('/exports/vendor-feeds', { params: { format } })
    return data
  },

  getPicklists: async (format: 'json' | 'csv' = 'json') => {
    const { data } = await api.get('/exports/picklists', { params: { format } })
    return data
  },

  getManifests: async (format: 'json' | 'csv' = 'json') => {
    const { data } = await api.get('/exports/manifests', { params: { format } })
    return data
  },

  downloadVendorFeed: (vendorId?: string, format: 'json' | 'csv' = 'csv') => {
    const params = new URLSearchParams({ format })
    if (vendorId) params.append('vendor_id', vendorId)
    return `/api/exports/vendor-feeds/download?${params}`
  }
}

export const mockApi = {
  generate: async (count: number = 5) => {
    const { data } = await api.post('/mock/generate', null, { params: { count } })
    return data
  }
}

export const rulesApi = {
  list: async () => {
    const { data } = await api.get('/rules')
    return data
  },

  seed: async () => {
    const { data } = await api.post('/rules/seed')
    return data
  }
}
```

- [ ] **Step 3: Commit**

```bash
git add .
git commit -m "feat: add TypeScript types and API service layer"
```

---

### Task 17: Create Dashboard Components

**Files:**
- Create: `dashboard/src/components/StatusBadge.tsx`
- Create: `dashboard/src/components/OrderTable.tsx`
- Create: `dashboard/src/components/StatusButtons.tsx`

- [ ] **Step 1: Create StatusBadge.tsx**

```tsx
// dashboard/src/components/StatusBadge.tsx
import type { OrderStatus } from '../types'

const statusStyles: Record<OrderStatus, string> = {
  pending: 'bg-gray-100 text-gray-800',
  validated: 'bg-blue-100 text-blue-800',
  sourcing: 'bg-yellow-100 text-yellow-800',
  packed: 'bg-purple-100 text-purple-800',
  out_for_delivery: 'bg-orange-100 text-orange-800',
  delivered: 'bg-green-100 text-green-800',
  exception: 'bg-red-100 text-red-800'
}

const statusLabels: Record<OrderStatus, string> = {
  pending: 'Pending',
  validated: 'Validated',
  sourcing: 'Sourcing',
  packed: 'Packed',
  out_for_delivery: 'Out for Delivery',
  delivered: 'Delivered',
  exception: 'Exception'
}

export function StatusBadge({ status }: { status: OrderStatus }) {
  return (
    <span className={`px-2 py-1 text-xs font-medium rounded-full ${statusStyles[status]}`}>
      {statusLabels[status]}
    </span>
  )
}
```

- [ ] **Step 2: Create OrderTable.tsx**

```tsx
// dashboard/src/components/OrderTable.tsx
import { Link } from 'react-router-dom'
import type { Order } from '../types'
import { StatusBadge } from './StatusBadge'

interface OrderTableProps {
  orders: Order[]
  isLoading: boolean
}

export function OrderTable({ orders, isLoading }: OrderTableProps) {
  if (isLoading) {
    return <div className="text-center py-8">Loading orders...</div>
  }

  if (orders.length === 0) {
    return <div className="text-center py-8 text-gray-500">No orders found</div>
  }

  return (
    <div className="overflow-x-auto">
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50">
          <tr>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Order ID</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Items</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Delivery</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-gray-200">
          {orders.map((order) => (
            <tr key={order.order_id} className="hover:bg-gray-50">
              <td className="px-6 py-4 whitespace-nowrap text-sm font-mono">{order.order_id}</td>
              <td className="px-6 py-4 whitespace-nowrap text-sm">{order.items.length} items</td>
              <td className="px-6 py-4 whitespace-nowrap">
                <StatusBadge status={order.status} />
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-sm">
                {order.delivery_window.date} {order.delivery_window.time_start}-{order.delivery_window.time_end}
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-sm">
                <Link
                  to={`/orders/${order.order_id}`}
                  className="text-blue-600 hover:text-blue-800"
                >
                  View
                </Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
```

- [ ] **Step 3: Create StatusButtons.tsx**

```tsx
// dashboard/src/components/StatusButtons.tsx
import { useState } from 'react'
import type { OrderStatus } from '../types'

interface StatusButtonsProps {
  currentStatus: OrderStatus
  onUpdate: (newStatus: OrderStatus, notes?: string) => Promise<void>
  isUpdating: boolean
}

const statusTransitions: Record<OrderStatus, OrderStatus[]> = {
  pending: ['validated', 'exception'],
  validated: ['sourcing', 'exception'],
  sourcing: ['packed', 'exception'],
  packed: ['out_for_delivery', 'exception'],
  out_for_delivery: ['delivered', 'exception'],
  delivered: [],
  exception: ['pending'] // Allow retry
}

export function StatusButtons({ currentStatus, onUpdate, isUpdating }: StatusButtonsProps) {
  const [notes, setNotes] = useState('')
  const availableTransitions = statusTransitions[currentStatus]

  if (availableTransitions.length === 0) {
    return <div className="text-gray-500 text-sm">No further actions available</div>
  }

  return (
    <div className="space-y-3">
      <div className="flex gap-2 flex-wrap">
        {availableTransitions.map((status) => (
          <button
            key={status}
            onClick={() => onUpdate(status, notes || undefined)}
            disabled={isUpdating}
            className={`px-4 py-2 rounded text-sm font-medium ${
              status === 'exception'
                ? 'bg-red-600 text-white hover:bg-red-700'
                : 'bg-blue-600 text-white hover:bg-blue-700'
            } disabled:opacity-50`}
          >
            {isUpdating ? 'Updating...' : `Mark ${status.replace('_', ' ')}`}
          </button>
        ))}
      </div>
      <input
        type="text"
        placeholder="Notes (optional)"
        value={notes}
        onChange={(e) => setNotes(e.target.value)}
        className="w-full px-3 py-2 border rounded text-sm"
      />
    </div>
  )
}
```

- [ ] **Step 4: Commit**

```bash
git add .
git commit -m "feat: add StatusBadge, OrderTable, StatusButtons components"
```

---

### Task 18: Create Dashboard Pages

**Files:**
- Create: `dashboard/src/App.tsx`
- Create: `dashboard/src/pages/Dashboard.tsx`
- Create: `dashboard/src/pages/OrderDetail.tsx`
- Create: `dashboard/src/pages/Exports.tsx`

- [ ] **Step 1: Create App.tsx with routing**

```tsx
// dashboard/src/App.tsx
import { Routes, Route, Link } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import OrderDetail from './pages/OrderDetail'
import Exports from './pages/Exports'

export default function App() {
  return (
    <div className="min-h-screen bg-gray-100">
      <nav className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-3">
          <div className="flex items-center justify-between">
            <h1 className="text-xl font-bold text-gray-900">CCD Fulfillment Dashboard</h1>
            <div className="flex gap-4">
              <Link to="/" className="text-gray-600 hover:text-gray-900">Orders</Link>
              <Link to="/exports" className="text-gray-600 hover:text-gray-900">Exports</Link>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto px-4 py-6">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/orders/:orderId" element={<OrderDetail />} />
          <Route path="/exports" element={<Exports />} />
        </Routes>
      </main>
    </div>
  )
}
```

- [ ] **Step 2: Create Dashboard.tsx**

```tsx
// dashboard/src/pages/Dashboard.tsx
import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { ordersApi, mockApi, rulesApi } from '../services/api'
import { OrderTable } from '../components/OrderTable'
import type { OrderStatus, StatusCounts } from '../types'

const statuses: OrderStatus[] = ['pending', 'validated', 'sourcing', 'packed', 'out_for_delivery', 'delivered', 'exception']

export default function Dashboard() {
  const [filter, setFilter] = useState<OrderStatus | undefined>()
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['orders', filter],
    queryFn: () => ordersApi.list(filter)
  })

  const generateMock = useMutation({
    mutationFn: (count: number) => mockApi.generate(count),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['orders'] })
  })

  const seedRules = useMutation({
    mutationFn: () => rulesApi.seed()
  })

  // Calculate status counts
  const allOrders = data?.orders || []
  const counts: StatusCounts = statuses.reduce((acc, s) => {
    acc[s] = allOrders.filter(o => o.status === s).length
    return acc
  }, {} as StatusCounts)

  return (
    <div className="space-y-6">
      {/* Status summary cards */}
      <div className="grid grid-cols-7 gap-4">
        {statuses.map((status) => (
          <button
            key={status}
            onClick={() => setFilter(filter === status ? undefined : status)}
            className={`p-4 rounded-lg text-center ${
              filter === status ? 'ring-2 ring-blue-500' : ''
            } ${status === 'exception' ? 'bg-red-50' : 'bg-white'} shadow`}
          >
            <div className="text-2xl font-bold">{counts[status] || 0}</div>
            <div className="text-xs text-gray-500 capitalize">{status.replace('_', ' ')}</div>
          </button>
        ))}
      </div>

      {/* Quick actions */}
      <div className="flex gap-2">
        <button
          onClick={() => generateMock.mutate(5)}
          disabled={generateMock.isPending}
          className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50"
        >
          {generateMock.isPending ? 'Generating...' : 'Generate 5 Mock Orders'}
        </button>
        <button
          onClick={() => seedRules.mutate()}
          disabled={seedRules.isPending}
          className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700 disabled:opacity-50"
        >
          {seedRules.isPending ? 'Seeding...' : 'Seed Default Rules'}
        </button>
      </div>

      {/* Orders table */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b">
          <h2 className="text-lg font-medium">
            Orders {filter && <span className="text-gray-500">({filter})</span>}
          </h2>
        </div>
        <OrderTable orders={data?.orders || []} isLoading={isLoading} />
      </div>
    </div>
  )
}
```

- [ ] **Step 3: Create OrderDetail.tsx**

```tsx
// dashboard/src/pages/OrderDetail.tsx
import { useParams, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { ordersApi } from '../services/api'
import { StatusBadge } from '../components/StatusBadge'
import { StatusButtons } from '../components/StatusButtons'
import type { OrderStatus } from '../types'

export default function OrderDetail() {
  const { orderId } = useParams<{ orderId: string }>()
  const queryClient = useQueryClient()

  const { data: order, isLoading } = useQuery({
    queryKey: ['order', orderId],
    queryFn: () => ordersApi.get(orderId!),
    enabled: !!orderId
  })

  const updateStatus = useMutation({
    mutationFn: ({ status, notes }: { status: OrderStatus; notes?: string }) =>
      ordersApi.updateStatus(orderId!, status, 'dashboard_user', notes),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['order', orderId] })
      queryClient.invalidateQueries({ queryKey: ['orders'] })
    }
  })

  if (isLoading) return <div>Loading...</div>
  if (!order) return <div>Order not found</div>

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Link to="/" className="text-blue-600 hover:text-blue-800">&larr; Back</Link>
        <h2 className="text-2xl font-bold">{order.order_id}</h2>
        <StatusBadge status={order.status} />
      </div>

      <div className="grid grid-cols-2 gap-6">
        {/* Order info */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="font-medium mb-4">Order Details</h3>
          <dl className="space-y-2 text-sm">
            <div><dt className="text-gray-500">Customer ID</dt><dd>{order.customer_id}</dd></div>
            <div><dt className="text-gray-500">Delivery</dt><dd>{order.delivery_window.date} {order.delivery_window.time_start}-{order.delivery_window.time_end}</dd></div>
            <div><dt className="text-gray-500">Created</dt><dd>{new Date(order.created_at).toLocaleString()}</dd></div>
          </dl>
        </div>

        {/* Status update */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="font-medium mb-4">Update Status</h3>
          <StatusButtons
            currentStatus={order.status}
            onUpdate={(status, notes) => updateStatus.mutateAsync({ status, notes })}
            isUpdating={updateStatus.isPending}
          />
        </div>
      </div>

      {/* Items */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="font-medium mb-4">Items ({order.items.length})</h3>
        <table className="min-w-full text-sm">
          <thead>
            <tr className="border-b">
              <th className="text-left py-2">Item</th>
              <th className="text-left py-2">Category</th>
              <th className="text-left py-2">Quantity</th>
              <th className="text-left py-2">Substitution OK</th>
            </tr>
          </thead>
          <tbody>
            {order.items.map((item) => (
              <tr key={item.item_id} className="border-b">
                <td className="py-2">{item.name}</td>
                <td className="py-2 capitalize">{item.category}</td>
                <td className="py-2">{item.quantity} {item.unit}</td>
                <td className="py-2">{item.substitution_ok ? 'Yes' : 'No'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Validation result */}
      {order.validation_result && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="font-medium mb-4">Validation Result</h3>
          <p className="mb-2">Status: <span className="font-medium">{order.validation_result.status}</span></p>
          {order.validation_result.issues.length > 0 && (
            <div className="mt-4">
              <h4 className="text-sm font-medium text-gray-700">Issues:</h4>
              <ul className="mt-2 space-y-1">
                {order.validation_result.issues.map((issue, idx) => (
                  <li key={idx} className={`text-sm ${issue.severity === 'error' ? 'text-red-600' : 'text-yellow-600'}`}>
                    {issue.message}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
```

- [ ] **Step 4: Create Exports.tsx**

```tsx
// dashboard/src/pages/Exports.tsx
import { useQuery } from '@tanstack/react-query'
import { exportsApi } from '../services/api'

export default function Exports() {
  const { data: vendorFeeds } = useQuery({
    queryKey: ['exports', 'vendor-feeds'],
    queryFn: () => exportsApi.getVendorFeeds('json')
  })

  const { data: picklists } = useQuery({
    queryKey: ['exports', 'picklists'],
    queryFn: () => exportsApi.getPicklists('json')
  })

  const { data: manifests } = useQuery({
    queryKey: ['exports', 'manifests'],
    queryFn: () => exportsApi.getManifests('json')
  })

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Exports</h2>

      {/* Vendor Feeds */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="font-medium mb-4">Vendor Feeds</h3>
        {vendorFeeds?.vendor_feeds?.length > 0 ? (
          <div className="space-y-2">
            {vendorFeeds.vendor_feeds.map((feed: any, idx: number) => (
              <div key={idx} className="flex items-center justify-between border-b pb-2">
                <div>
                  <span className="font-medium">{feed.vendor_name}</span>
                  <span className="text-gray-500 text-sm ml-2">{feed.total_items} items</span>
                </div>
                <div className="flex gap-2">
                  <a href={exportsApi.downloadVendorFeed(feed.vendor_id, 'json')} className="text-blue-600 text-sm">JSON</a>
                  <a href={exportsApi.downloadVendorFeed(feed.vendor_id, 'csv')} className="text-blue-600 text-sm">CSV</a>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-gray-500">No vendor feeds available. Validate some orders first.</p>
        )}
      </div>

      {/* Pick Lists */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="font-medium mb-4">Pick/Pack Lists</h3>
        {picklists?.picklist ? (
          <div className="flex items-center justify-between">
            <span>{picklists.picklist.total_orders} orders</span>
            <div className="flex gap-2">
              <button className="text-blue-600 text-sm">Download JSON</button>
              <button className="text-blue-600 text-sm">Download CSV</button>
            </div>
          </div>
        ) : (
          <p className="text-gray-500">No pick lists available.</p>
        )}
      </div>

      {/* Manifests */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="font-medium mb-4">Delivery Manifests</h3>
        {manifests?.manifest ? (
          <div className="flex items-center justify-between">
            <span>{manifests.manifest.total_stops} stops</span>
            <div className="flex gap-2">
              <button className="text-blue-600 text-sm">Download JSON</button>
              <button className="text-blue-600 text-sm">Download CSV</button>
            </div>
          </div>
        ) : (
          <p className="text-gray-500">No manifests available.</p>
        )}
      </div>
    </div>
  )
}
```

- [ ] **Step 5: Run and verify dashboard**

```bash
cd dashboard
npm run dev
# Backend must be running: cd ../backend && python main.py
# Verify: http://localhost:5173 shows dashboard
```

- [ ] **Step 6: Commit**

```bash
git add .
git commit -m "feat: add Dashboard, OrderDetail, and Exports pages"
```

---

## End of Chunk 5

Chunk 5 completes the React dashboard. The fullstack application is now functional.

---

## Chunk 6: Final Setup & Documentation

### Task 19: Create Firebase Configuration

**Files:**
- Create: `firebase/firebase.json`
- Create: `firebase/firestore.rules`
- Create: `.env.example`

- [ ] **Step 1: Create firebase.json**

```json
{
  "firestore": {
    "rules": "firestore.rules",
    "indexes": "firestore.indexes.json"
  },
  "emulators": {
    "firestore": { "port": 8080 },
    "ui": { "enabled": true, "port": 4000 }
  }
}
```

- [ ] **Step 2: Create firestore.rules**

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Development: allow all (replace with auth rules for production)
    match /{document=**} {
      allow read, write: if true;
    }
  }
}
```

- [ ] **Step 3: Create .env.example**

```bash
# Backend environment
ENVIRONMENT=development
DEBUG=true
FIREBASE_PROJECT_ID=ccd-healthlink-routing
FIREBASE_EMULATOR_HOST=localhost:8080

# Dashboard
VITE_API_URL=http://localhost:8000
```

- [ ] **Step 4: Commit**

```bash
git add .
git commit -m "feat: add Firebase configuration and environment template"
```

---

### Task 20: Create Handoff Documentation

**Files:**
- Create: `docs/architecture.md`
- Create: `docs/api-reference.md`

- [ ] **Step 1: Create architecture.md**

```markdown
# CCD-HealthLink360 Routing System Architecture

## Overview

Event-driven pipeline that transforms grocery lists into fulfillment operations.

## Pipeline Stages

1. **Ingest** - Receives grocery lists, creates orders
2. **Validate** - Applies business rules (allergies, quantities, cutoffs)
3. **Transform** - Generates vendor feeds, pick lists, manifests
4. **Export** - Produces downloadable CSV/JSON files

## Tech Stack

- **Backend**: Python 3.11+, FastAPI, Firebase
- **Frontend**: React 18, Vite, Tailwind CSS
- **Database**: Firestore
- **Storage**: Firebase Storage

## Running Locally

```bash
# Terminal 1: Firebase emulator
cd firebase && firebase emulators:start

# Terminal 2: Backend
cd backend && pip install -e ".[dev]" && python main.py

# Terminal 3: Dashboard
cd dashboard && npm install && npm run dev
```

## API Base URL

- Development: http://localhost:8000/api
- Swagger docs: http://localhost:8000/docs
```

- [ ] **Step 2: Create api-reference.md**

```markdown
# API Reference

## Orders

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/orders` | POST | Create order |
| `/api/orders` | GET | List orders |
| `/api/orders/{id}` | GET | Get order |
| `/api/status/orders/{id}` | PUT | Update status |

## Exports

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/exports/vendor-feeds` | GET | Get vendor feeds |
| `/api/exports/picklists` | GET | Get pick lists |
| `/api/exports/manifests` | GET | Get manifests |

## Rules

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/rules` | GET | List rules |
| `/api/rules` | POST | Create rule |
| `/api/rules/seed` | POST | Seed defaults |

## Mock Data

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/mock/generate?count=N` | POST | Generate test orders |
```

- [ ] **Step 3: Commit all documentation**

```bash
git add .
git commit -m "docs: add architecture and API reference documentation"
```

---

### Task 21: Final Verification

- [ ] **Step 1: Run all backend tests**

```bash
cd backend
pytest -v --cov=. --cov-report=term-missing
```
Expected: All tests pass, coverage > 70%

- [ ] **Step 2: Start full stack and test manually**

```bash
# Terminal 1
cd firebase && firebase emulators:start

# Terminal 2
cd backend && python main.py

# Terminal 3
cd dashboard && npm run dev
```

Manual test checklist:
- [ ] Dashboard loads at http://localhost:5173
- [ ] Click "Seed Default Rules" - succeeds
- [ ] Click "Generate 5 Mock Orders" - creates orders
- [ ] Orders appear in table
- [ ] Click "View" on an order - detail page loads
- [ ] Update order status - status changes
- [ ] Navigate to Exports - shows available exports

- [ ] **Step 3: Final commit**

```bash
git add .
git commit -m "chore: complete CCD-HealthLink360 routing system MVP"
```

---

## Summary

| Chunk | Tasks | Description |
|-------|-------|-------------|
| 1 | 1-4 | Project setup, all data models |
| 2 | 5-7 | Firebase service, rules engine |
| 3 | 8-11 | Pipeline stages, transformers |
| 4 | 12-14 | All API endpoints |
| 5 | 15-18 | React dashboard |
| 6 | 19-21 | Firebase config, docs, verification |

**Total: 21 tasks, ~75 files**

The system is now complete and ready for pilot testing.
