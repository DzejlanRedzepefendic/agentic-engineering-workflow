---
description: New refund code with three bugs and one decoy that only looks like SQL injection.
tags: [review]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---
I just added list_orders and refund_order in shop/orders.py, with tests in tests/test_refunds.py. Review them before I merge.
