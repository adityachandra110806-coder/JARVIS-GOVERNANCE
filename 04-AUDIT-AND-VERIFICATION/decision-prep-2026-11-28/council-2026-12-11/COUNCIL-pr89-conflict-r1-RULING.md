## RULING

**Adopt option (b).** Add exactly one tree-identical merge commit to `integrate/m1-night-shift` for draft PR #89. Its first parent must be `ec1c093`, its second parent `c3ad34b`, and its tree must be `65f5cb95776ca109f1db9e89bd61260ef82213b2`. Publish it with a normal fast-forward push to that feature branch. Keep the existing Decision 45 draft PRs and their base branches.

## REASONS

- The local history confirms three merge bases. The publishing record reports a clean local merge, and its result is exactly the tree at `ec1c093`. Recording `c3ad34b` as a parent gives #89 a single merge base and resolves the ancestry issue before Javed’s merge window. [Publishing record](D:/jarvis-work/prs/RESULT-push-m1.md)
- **#90 will be one commit ahead and seven behind its updated base**, given the recorded tips. Its Files changed diff should still show the two sandbox-pin files, and GitHub should compute it as `MERGEABLE`. A branch rule may still require it to be up to date. The immediate head/base pairs of #91–#93 stay the same, so their diffs and mergeability should stay as published. All four heads will lack the new #89 merge commit.

## CONDITIONS

1. Recheck the live base and head SHAs for #84 and #89–#93 before acting. If any differ from the sheet and publishing record, stop and recompute. Prepare the merge with the message `merge bundle/platform c3ad34b into integrate/m1-night-shift`. Verify the two parents in order and the exact tree before pushing. A conflict or different tree requires review before publication.
2. After the push, wait for GitHub to recompute `mergeable` and `mergeStateStatus` for #89–#93. Confirm #89 clears `CONFLICTING`/`DIRTY` and #90 still shows only its sandbox-pin diff. Update #89’s reviewer note with the new SHA, tree equality, and live result. Keep `git diff b74ce9a ec1c093` as the M1-only review comparison. If #90 is `CONFLICTING` or branch rules require an update, bring that result back to Council before changing a downstream head. [#89 draft body](D:/jarvis-work/prs/PR-m1-night-shift.md)
3. Keep the stack in draft pending its existing gates, including full green Windows and Linux evidence on the reviewed combined tip. The publication record has full Linux evidence at `5d5a40d` and leaves the full Windows run on that tip open. Preserve Javed’s order: #82 → #86 → #81 → #87 → #85 → #80 → #83 → #84 → #89 → #90 → #91 → #92 → #93. The repair authorizes no force-push or master operation. [Publishing record](D:/jarvis-work/prs/RESULT-push-m1.md)
4. Base the later b6r1 blocker draft on `m1/review-fixes` at the verified #93 head. Require that exact commit to be an ancestor of the blocker head and check that the PR diff contains only b6r1 work. The current local `b6r1/integration` tip `e0be1c6` fails that ancestry check against `5d5a40d`.

## DISSENT/RISKS

Option (a) leaves a known GitHub blocker for Javed to resolve during the merge sequence. Updating the entire stack now would move four more heads and could rerun checks or invalidate reviews. GitHub’s live query was blocked in this session, so the reported statuses are from publication and the post-push statuses are predictions. No files or refs were changed.

**Ruled by:** Council (delegated by Aditya, G-3).  
**Second-person check:** pending (Javed).