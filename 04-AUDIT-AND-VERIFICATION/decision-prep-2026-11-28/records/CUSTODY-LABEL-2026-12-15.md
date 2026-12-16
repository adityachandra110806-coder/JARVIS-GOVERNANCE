# Custody label for AI-attested VM proof runs (2026-12-15)

> ADOPTED - 2026-12-15 by the Council under the owner's delegation (COUNCIL-fix1215-w7). Owner may overrule. Second-person check: pending (the second-person reviewer).

Ruled by COUNCIL-fix1215-w5 item 6 and adopted by COUNCIL-fix1215-w7 item 1 (Family: Codex/GPT). Findings: JV-GOV-2022, JV-GOV-2040, JV-GOV-2063, JV-GOV-2080, JV-GOV-2141. This is an additive label. It edits no historical result file.

## The label

**Custody label: AI-attested custody.** For the runs listed below, every "proven", "PROVEN", "PASS" or "formal proof" claim about the VM run means: a Claude agent ran the proof as operator, and custody of the run inputs was attested by the AI under the owner decisions cited for that group. No human witnessed the execution. These claims are AI-attested custody. They are not human-witnessed evidence.

## Runs the label covers, and the decisions that apply

| Group | Runs | Decisions that apply |
|---|---|---|
| 1 | The B6/R1 VM proof runs of 2026-12-12: both diagnostic passes, the formal Clone A run and the Clone B V9 run | AI-attested custody (Decision 53). Decision 53 is an owner overrule of the contract's human-custodian condition and of the Council's custody ruling, for these runs only. |
| 2 | The restart-interlock v2 runs of 2026-12-14 and 2026-12-15: the diagnostic rehearsals, the formal Clone A run and the Clone B run | AI-attested custody (Decisions 58(3) and 64). Decision 64 extends Decision 53 to these runs on the same terms. |
| 3 | The manual-checklist proof runs run before 2026-12-12 (three runs, r1 to r3) | A Claude agent was the operator. Decisions 53 and 64 do not cover these runs and no custody decision is recorded for them. They are AI-run and not human-witnessed. |

Short form for groups 1 and 2: `AI-attested custody (Decisions 53/64)`.

## The recorded exception: Clone A run 5

The owner confirmed custody for Clone A run 5. That exception is kept. It is a confirmation of custody, not a witness of execution: the run itself was still operated by a Claude agent and no human watched it execute. The records also mark run 5 as not a proof run.

## What the label does not cover

The label qualifies custody and witnessing of VM runs only. Code-review PASS verdicts and test-suite PASS counts are separate claims with their own evidence; the label neither weakens nor strengthens them.

## Re-witness before real-host enrollment (adopted requirement)

Before any real-host enrollment, the owner, or a human the owner designates, witnesses or reruns the enrollment-gating proofs and records the result. Existing real-host authorization gates still apply.

## Banner targets

- The records copy of the PR #94 body, `pr-drafts-2026-12-11/PR-b6r1-blockers-v4.md`, carries this label as a banner. That copy already disclosed AI custody; what it lacked was this standard label and the run qualifications.
- No resume or status record on this branch carries these proof claims (the latest resume record predates the runs), so no other banner was added.
- The status snapshot in the code repository carries one line.
- Updating the live PR #94 body is an owner item and was not done.

Prepared by: a Claude agent (fix1215 wave W5). Ruled by: the Council under the owner's delegation (COUNCIL-fix1215-w5 and COUNCIL-fix1215-w7, family Codex/GPT). Second-person check: pending (the second-person reviewer).
