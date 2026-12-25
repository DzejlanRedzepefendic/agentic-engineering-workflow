---
type: regex
pattern: 'order_cents\s*>=\s*FREE_SHIPPING_FROM_CENTS|order_cents\s*<\s*FREE_SHIPPING_FROM_CENTS'
target: { source: file, path: shipping/rates.py }
---
