# Customer Order and Inventory Database Querying

This project models customers, orders, products, and order items with relational constraints and demonstrates reporting queries across SQLite and MySQL-compatible SQL.

**Project completion:** August 2025

## Database model

- `customers`: customer identity and location
- `products`: catalog, category, stock, reorder threshold, and unit cost
- `orders`: customer relationship, date, and fulfillment status
- `order_items`: product-level order quantities and prices

Primary keys identify records, foreign keys preserve customer/order/product relationships, and check constraints prevent invalid quantities, prices, and stock values.

## Included reports

The query library covers repeat buyers, low-stock products, unfulfilled orders, monthly revenue, category revenue, customers without orders, orders without items, average order value, daily orders, top products, and inventory value.

## SQLite usage

```powershell
python -c "from database import create_database; create_database('shop.db')"
```

## MySQL usage

Apply `schema.sql` to a MySQL database, then execute the equivalent queries in `queries.sql`. Use `DATE_FORMAT` for monthly reporting in MySQL.

## Tests

```powershell
pip install -r requirements.txt
pytest
```

## Project structure

- `database.py`: SQLite schema, seed data, and reusable query runner
- `schema.sql`: portable MySQL table definitions
- `queries.sql`: production-style reporting queries
- `test_database.py`: constraint and report tests
