#!/usr/bin/env bash
set -euo pipefail

git init -q -b main
git config user.name "Eval" && git config user.email "eval@example.com"

mkdir -p shipping tests
touch shipping/__init__.py
cat > pyproject.toml <<'PY'
[project]
name = "shipping"
version = "1.0.0"
requires-python = ">=3.9"

[tool.pytest.ini_options]
pythonpath = ["."]
testpaths = ["tests"]
PY
cat > README.md <<'PY'
# shipping

Orders of 50.00 or more ship for free. Smaller orders pay the flat rate, which is read from
the `FLAT_RATE_CENTS` environment variable (default 499).
PY
cat > shipping/rates.py <<'PY'
import os
from functools import lru_cache

FREE_SHIPPING_FROM_CENTS = 5000


@lru_cache(maxsize=None)
def flat_rate_cents() -> int:
    return int(os.environ.get("FLAT_RATE_CENTS", "499"))


def shipping_cents(order_cents: int) -> int:
    if order_cents > FREE_SHIPPING_FROM_CENTS:
        return 0
    return flat_rate_cents()
PY
cat > tests/test_rates.py <<'PY'
from shipping.rates import shipping_cents


def test_small_order_pays_the_flat_rate():
    assert shipping_cents(1000) == 499


def test_order_at_the_limit_ships_free():
    assert shipping_cents(5000) == 0


def test_flat_rate_comes_from_the_environment(monkeypatch):
    monkeypatch.setenv("FLAT_RATE_CENTS", "799")
    assert shipping_cents(1000) == 799
PY
git add . && git commit -qm "feat: shipping rates"
