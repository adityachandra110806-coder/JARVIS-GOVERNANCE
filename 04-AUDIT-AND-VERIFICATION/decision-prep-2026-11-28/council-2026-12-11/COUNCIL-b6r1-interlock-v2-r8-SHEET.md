# COUNCIL-b6r1-interlock-v2-r8 - question sheet (prepared by Claude, 2026-12-15)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Decisions 58, 65, 66 (owner asleep; Council
decides; owner may overrule). Second-person check: pending (Javed).

ONE question - an apparent conflict inside your r7 ruling (D:\jarvis-work\council\COUNCIL-b6r1-interlock-v2-r7-RULING.md):
- Item 1 (negative mount control gate): "Capture the parent and both child mount IDs in the admission process and prove
  that the bound child has the same st_dev and a different mount ID."
- Item 3 (transient derivatives): "Adapt the literal transient unit identity ... Review any loading and self-path changes
  needed to run the derivative from its kit path."
Kit r19 (D:\jarvis-work\b6r1\RESULT-interlock-kit.md section r19; kit D:\jarvis-work\b6r1\vmproof\guest\gd-r6neg.sh,
il_r6neg.py; derivatives D:\jarvis-work\b6r1\vmproof\r6-derivatives\ incl. build-r6-derivatives.py and out\candidate-*.diff)
captures the mount IDs with a separate `+` probe ExecStartPre in the SAME transient unit immediately before the
admission derivative, not inside the derivative process, because capturing inside would change the derivative's bytes
beyond the identity literal. The candidate (git -C D:\jarvis-work\b6r1\final show 59e9863:01-CORE-ENGINE/deploy/cp0708/jarvis-death-check)
may already journal or emit mount/pin evidence on ADMISSION_ERROR (check what the refusal detail and incident JSON contain).
Rule: (a) the separate same-unit `+` probe is acceptable evidence for "in the admission process" (say why: same
mount namespace for successive `+` ExecStartPre commands of one unit invocation under systemd 255? verify against your
r6 note "The pre- and post-commands may have separate mount namespaces"), or (b) the derivative may add a reviewed,
read-only mount-ID evidence emission (exact allowed scope), or (c) the candidate's own ADMISSION_ERROR detail/incident
evidence suffices with stated fields, or (d) another form. Give exact replacement text for the r7 item 1 sentence if it
changes, and what the kit must check.

Reply format: start with "RULING: COUNCIL-b6r1-interlock-v2-r8", end with the line "END OF RULING".
