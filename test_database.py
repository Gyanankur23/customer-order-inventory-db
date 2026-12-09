from database import create_database, run_query


def test_schema_constraints(tmp_path):
    connection = create_database(tmp_path / "shop.db")
    try:
        connection.execute("INSERT INTO products (product_name, category, stock_quantity, reorder_level, unit_cost) VALUES ('Invalid', 'Test', -1, 1, 1)")
    except Exception:
        pass
    else:
        raise AssertionError("negative stock should be rejected")
    connection.close()


def test_seeded_reports(tmp_path):
    connection = create_database(tmp_path / "shop.db")
    assert run_query(connection, "repeat_buyers")
    assert run_query(connection, "unfulfilled_orders")
    assert run_query(connection, "monthly_revenue")
    assert run_query(connection, "low_stock")
    connection.close()
