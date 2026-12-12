# COUNCIL-b6r1-trip-sweeprole-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner Aditya delegated rulings
(G-3) and asked that open questions go to the Council. Second-person check: pending (Javed).

Inputs: contract D:\jarvis-work\blockers\CONTRACT-B6-R1.md revision 2.2 (3.4, 3.4a "writer re-checks
and refuses", 3.8, 5.1, 6 WP-B/WP-C/WP-P1); review D:\jarvis-work\b6r1\REVIEW-B.md (F1); builder
report D:\jarvis-work\b6r1\RESULT-B.md (deviation D2) and D:\jarvis-work\b6r1\RESULT-C.md (problem);
code: D:\jarvis-work\b6r1\c (branch b6r1/c-client: core/state_protocol.py, core/state_writer.py,
core/safety.py KillSwitch.trip, tests/test_preflight_roles.py).

Q1 (REVIEW-B F1, High). The writer refuses a TRIP whose reason exceeds 500 chars, whose `by` exceeds
100 chars, or that contains a lone surrogate; then only the client process latches and nothing durable
is written, so other processes do not see the halt. Today's in-process KillSwitch.trip accepts any
reason. Proposal: for TRIP ONLY, the writer normalizes the text (replace lone surrogates, truncate
reason to 500 / by to 100 with a visible suffix) and STILL records the durable trip; the client (WP-C)
also truncates before sending; tests prove an over-long / malformed reason still produces a durable
trip in both sinks. All other verbs keep refuse-on-invalid. Rule APPROVE / AMEND (exact text for 3.4a
and the TRIP verb row) / REJECT.

Q2 (WP-C problem). P1's census test
tests/test_preflight_roles.py::test_t11_sweep_role_literal_and_constant_appear_only_where_expected
allows the literal "reconciliation_sweep" only in core/bootstrap.py and core/reconciliation_sweep.py.
WP-B's core/state_protocol.py:68 defines SWEEP_ROLE = "reconciliation_sweep" (used to bind
SWEEP_PASS to the sweep role, contract 3.8 / CQ-3). Options: (a) admit core/state_protocol.py in the
test's allowlist (reviewed change), (b) state_protocol imports the constant from core.bootstrap
instead of redefining the literal (then the constant-name rule must admit that import), (c) other.
Which, with exact conditions, keeping the census's purpose (no other caller can select the sweep role)?

Output: per item RULING, REASONS, CONDITIONS (exact text); DISSENT/RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
