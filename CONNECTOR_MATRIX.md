# Connector matrix

DEMO source-logical mapping only; real-world status UNVERIFIED. No nearest-floor/core matching. Each endpoint is a shared boundary point of the explicit source LIFT_A core and CIRCULATION. Logical elevator travel is bidirectional for the demo; actual public service, stopping pattern, door and accessible dimensions require survey. FB source uncertainty explicitly says inter-floor identity/registration unresolved; this mapping uses source aligned core identity as a demo assumption, never as field certification.

| From | To | Connector ID | Type | Direction | Status |
|---|---|---|---|---|---|
| FB [115.33155139192473, 39.1565211417212] | F1 [115.33155139192473, 43.5565211417212] | LIFT_A | elevator | both (demo logical) | DEMO_SOURCE_LOGICAL / field UNVERIFIED |
| F1 [115.33155139192473, 43.5565211417212] | F2 [115.33155139096237, 43.5565211417212] | LIFT_A | elevator | both (demo logical) | DEMO_SOURCE_LOGICAL / field UNVERIFIED |
| F2 [115.33155139096237, 43.5565211417212] | F3 [115.33155139192473, 43.5565211417212] | LIFT_A | elevator | both (demo logical) | DEMO_SOURCE_LOGICAL / field UNVERIFIED |
| F3 [115.33155139192473, 43.5565211417212] | F4 [115.33155139192473, 43.5565211417212] | LIFT_A | elevator | both (demo logical) | DEMO_SOURCE_LOGICAL / field UNVERIFIED |
| F4 [115.33155139192473, 43.5565211417212] | F5 [115.33155139192473, 43.5565211417212] | LIFT_A | elevator | both (demo logical) | DEMO_SOURCE_LOGICAL / field UNVERIFIED |
| F5 [115.33155139192473, 43.5565211417212] | F6 [115.33155139192473, 39.1565211417212] | LIFT_A | elevator | both (demo logical) | DEMO_SOURCE_LOGICAL / field UNVERIFIED |
| F6 [115.33155139192473, 39.1565211417212] | F7 [115.33155139192473, 39.1565211417212] | LIFT_A | elevator | both (demo logical) | DEMO_SOURCE_LOGICAL / field UNVERIFIED |

Evidence: exact `core_id=LIFT_A`, `role=lift_bank`, shared public circulation boundary on every layer; explicit endpoints and immutable source hash in `data/demo/connector_mapping.json`. All public multi-floor routes can use this single evidenced core; no claim that all banks are public.

Other elevators B_W/B_E: same IDs retained and public boundary contacts listed in inventory; no travel links activated. Escalators: actual operating direction is absent; BLOCKED for public multi-floor links. Escape stairs: public access/direction unverified; BLOCKED. Source ancillary landing/approach lines do not authorize routing through occupied tenants. A missing mapping or endpoint is a hard route error.