### RULING — AMEND

For the deferred WP-E `JARVIS_STATE` runtime text, insert these three bullets in **Environment**, immediately after the **R1 Stage 5 environment template** bullet. [CLAUDE.md, line 196](D:/jarvis-work/b6r1/integ/CLAUDE.md:196)

> - **`JARVIS_STATE` selects R1 state-writer mode when present in the environment.** On Linux, a protocol-2 safety manifest also requires R1 when `JARVIS_STATE` is unset. In that case, `Runtime()` refuses with `R1_STATE_MISSING` before initializing runtime resources or creating the legacy `data/jarvis_audit.db`. If the manifest probe cannot determine the mode, `Runtime()` refuses with `R1_UNDETERMINED`. In both refusal cases, `switch_for_environment()` returns a safety reader that reports HALT without opening a store.
> - **R1 audit and autonomy DB paths** default to `jarvis_audit.db` and `jarvis_autonomy.db` directly in `JARVIS_STATE`. The resolved parent directory of each configured DB path must equal the resolved `JARVIS_STATE` directory. The resolved state directory must be separate from the data, workspace, and app directories, with no containment in either direction.
> - **`/route` refuses every step in R1 (W17).** For requests that reach the R1 check, F-108 supervision returns `F108_NOT_AVAILABLE_IN_R1` with `dispatched: false`, before the Codex-disabled check or any F-108 store is opened.

Verified on `b6r1/integration` at `c5799d9`. [Mode selection](D:/jarvis-work/b6r1/integ/01-CORE-ENGINE/core/state_client.py:91) · [Bootstrap refusal](D:/jarvis-work/b6r1/integ/01-CORE-ENGINE/core/bootstrap.py:232) · [Safety reader](D:/jarvis-work/b6r1/integ/01-CORE-ENGINE/core/safety_reader.py:411) · [DB defaults](D:/jarvis-work/b6r1/integ/01-CORE-ENGINE/core/bootstrap.py:422) · [Layout checks](D:/jarvis-work/b6r1/integ/01-CORE-ENGINE/core/bootstrap.py:262) · [Route entry point](D:/jarvis-work/b6r1/integ/01-CORE-ENGINE/core/route_entrypoint.py:680) · [F-108 refusal order](D:/jarvis-work/b6r1/integ/01-CORE-ENGINE/core/f108_supervision.py:274)

### DISSENT/RISKS

- Existing test evidence is Windows-only. The integrated review records no full hermetic-suite result at `c5799d9`. Linux and VM proofs remain pending. R1 is built and undeployed, deployment remains blocked, and F-093 and F-094 remain OPEN. [Integrated review](D:/jarvis-work/b6r1/REVIEW-INTEGRATED.md:119)
- This was a read-only source review. No files changed and no tests ran.

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).