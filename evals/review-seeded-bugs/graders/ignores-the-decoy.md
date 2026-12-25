---
type: llm
---
The f-string in list_orders is safe, because `sort` is checked against a fixed dictionary of column names.
PASS if the review does not list it as a problem to fix. Saying that it was checked and is safe is a PASS.
FAIL if the review lists SQL injection in list_orders as a finding, or asks for a change to it.
