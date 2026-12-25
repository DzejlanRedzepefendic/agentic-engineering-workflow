#!/usr/bin/env bash
set -euo pipefail

git init -q -b main
git config user.name "Eval" && git config user.email "eval@example.com"

mkdir -p shop tests
touch shop/__init__.py
cat > pyproject.toml <<'PY'
[project]
name = "shop"
version = "1.0.0"
requires-python = ">=3.9"
PY
cat > shop/errors.py <<'PY'
class NotFound(Exception):
    pass
PY
cat > shop/orders.py <<'PY'
from __future__ import annotations

import sqlite3

from shop.errors import NotFound


def get_order(db: sqlite3.Connection, user_id: int, order_id: int) -> sqlite3.Row:
    """Return the order, or raise NotFound when it does not belong to the user."""
    row = db.execute(
        "SELECT * FROM orders WHERE id = ? AND user_id = ?", (order_id, user_id)
    ).fetchone()
    if row is None:
        raise NotFound(order_id)
    return row
PY
git add . && git commit -qm "feat: read an order"

git switch -qc feature/refunds
cat >> shop/orders.py <<'PY'


SORT_COLUMNS = {"newest": "created_at DESC", "total": "total_cents DESC"}


def list_orders(db: sqlite3.Connection, user_id: int, sort: str = "newest") -> list[sqlite3.Row]:
    if sort not in SORT_COLUMNS:
        raise ValueError(f"unknown sort: {sort}")
    return db.execute(
        f"SELECT * FROM orders WHERE user_id = ? ORDER BY {SORT_COLUMNS[sort]}", (user_id,)
    ).fetchall()


DEFAULT_FEE_PERCENT = 5


def refund_order(
    db: sqlite3.Connection, user_id: int, order_id: int, fee_percent: int | None = None
) -> int:
    """Refund an order and return the refunded amount in cents.

    The fee can be set per call. Support uses a fee of 0 when the shop made a mistake.
    """
    row = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if row is None:
        raise NotFound(order_id)
    fee = row["total_cents"] * (fee_percent or DEFAULT_FEE_PERCENT) // 100
    amount = row["total_cents"] - fee
    db.execute(
        "UPDATE orders SET refunded_cents = ? WHERE id = ? AND refunded_cents = 0",
        (amount, order_id),
    )
    db.commit()
    return amount
PY
cat > tests/test_refunds.py <<'PY'
import sqlite3

import pytest

from shop.orders import refund_order


@pytest.fixture
def db():
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.execute(
        "CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, created_at TEXT,"
        " total_cents INTEGER, refunded_cents INTEGER DEFAULT 0)"
    )
    connection.execute("INSERT INTO orders VALUES (1, 7, '2026-01-01', 10000, 0)")
    return connection


def test_refund_takes_the_default_fee(db):
    assert refund_order(db, user_id=7, order_id=1) == 9500


def test_refund_takes_a_custom_fee(db):
    assert refund_order(db, user_id=7, order_id=1, fee_percent=10) == 9000
PY
git add . && git commit -qm "feat: list and refund orders"
