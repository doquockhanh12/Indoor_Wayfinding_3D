# Regression evidence — 2026-11-17

## V1-E2E-001 — Previously published version unavailable for rollback

Symptom: version preview calls every non-current version `draft`; Admin disables rollback for draft.
Root cause: publication history was omitted from the API status calculation.
Invariant: current is published, historically published is archived, never-published is draft. Only one version is current per floor.
Regression: `qa/test_acceptance_lifecycle.py::AcceptanceLifecycle::test_TST02_TST08_history_and_unaffected_floor_routes`.
RED CONFIRMED: `qa/lifecycle-before.junit.xml`, expected archived, actual draft. Other floor versions and unaffected routes are also asserted.
Fix: reuse existing publication AuditLog to classify both list and preview responses in `wayfinding/views.py`.
Verification: pending rerun and real UI publish/rollback.

## V1-E2E-002 — Overlapping projected labels

Observed in IAB F1 overview screenshot. Projection/occlusion exists but no collision check. Requires route-scoped regression and UI verification before acceptance.

## V1-E2E-003 — Hallway view and overlays obscure route

Observed at QA F1, with original source geometry. See `qa/iab/guest_hallway_before.jpg`. Camera on source-boundary landing, horizontal viewing angle and overlaid instructions need review together; do not move source polygons to mask the issue.
