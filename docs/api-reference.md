# API Reference

## Core Endpoints

- `GET /health`: health check
- `POST /api/orders`: create and process one order
- `POST /api/orders/batch`: create and process multiple orders
- `GET /api/orders`: list orders, optional `status` filter
- `GET /api/orders/{order_id}`: fetch order details with status history
- `PUT /api/orders/{order_id}/status`: move an order through fulfillment states
- `POST /api/orders/{order_id}/reprocess`: create a fresh processed copy from an existing order

## Rules

- `GET /api/rules`: list rules
- `POST /api/rules`: create a rule
- `GET /api/rules/{rule_id}`: fetch one rule
- `PUT /api/rules/{rule_id}`: update a rule
- `DELETE /api/rules/{rule_id}`: deactivate a rule
- `POST /api/rules/seed`: load the default ruleset
- `POST /api/rules/{rule_id}/test`: test one rule against a grocery list payload

## Exports

- `GET /api/exports`: list all export objects
- `GET /api/exports/vendor-feeds?format=json|csv`
- `GET /api/exports/picklists?format=json|csv`
- `GET /api/exports/manifests?format=json|csv`
- `GET /api/exports/vendor-feeds/{feed_id}/download?format=json|csv`

## Mock Data

- `POST /api/mock/generate?count=N`: generate and process mock grocery lists
