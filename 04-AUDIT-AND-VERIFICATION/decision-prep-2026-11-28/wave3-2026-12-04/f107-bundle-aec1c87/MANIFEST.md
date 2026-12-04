# MANIFEST: F-107 D1 r2 review packet at aec1c87 (2026-12-04)

Built by Claude (the coding assistant) with `D:\jarvis-work\f107-scripts\build_bundle_aec1c87.py` and `manifest_aec1c87.py`. Pin: master `aec1c878fde45c68620283d60f312f44b1f5aeeb`. `SHA256SUMS` covers every file except itself (this MANIFEST included).

| File | Bytes | SHA-256 | Role | Independence |
|---|---|---|---|---|
| `01-target-aec1c87/core/audit_log.py` | 29379 | `ddef284776ec921e92cda21697dff0b66af95777f67dee48072369ed7b00a200` | Unpatched repository file at aec1c87 (committed bytes) | repository copy |
| `01-target-aec1c87/core/f108_launcher.py` | 8605 | `8114d6f59fd9695375f3c59556fa953546e77ec6c8934b8da84155434e3cf992` | Unpatched repository file at aec1c87 (committed bytes) | repository copy |
| `01-target-aec1c87/tests/test_f108_proposal.py` | 18447 | `a99b9792cee74f388daa965778b00b63e4f0795c7e9b965928201dea45dd2034` | Unpatched repository file at aec1c87 (committed bytes) | repository copy |
| `01-target-aec1c87/tests/test_h0.py` | 48677 | `b8900bf740d45422c282c952e7987072cb6abd6e319d4b56a47ab3fff1d347b7` | Unpatched repository file at aec1c87 (committed bytes) | repository copy |
| `02-patch/APPLIED-DIFF-aec1c87.diff` | 18116 | `a738785dde952bfa4e405ef362244c9a06630036aec40de44d2f2289cbbf86cf` | Scratch output of applying the patch (never committed) | NON-INDEPENDENT |
| `02-patch/F-107-D1-PROPOSED.patch` | 17272 | `f0942f4c8de7c74488c2675a20bac8aee776fce925163b088eb8316b499a5167` | The D1 r2 patch under review | pinned input (independently reviewed r2) |
| `02-patch/audit_log.py.PATCHED-SCRATCH-ONLY` | 33395 | `c75d9a72f25dd8a77b710a07441be9b17e559c866bde7b175eb97a89a001520f` | Scratch output of applying the patch (never committed) | NON-INDEPENDENT |
| `02-patch/test_f107_writer_order.py.PATCHED-SCRATCH-ONLY` | 10147 | `1f0a06f94a74d05a9f92291b7651aa2bb73f5b78ce231bda48c8a860aa9b58d5` | Scratch output of applying the patch (never committed) | NON-INDEPENDENT |
| `03-census/CALLER-CENSUS-aec1c87.md` | 69164 | `ca6573c4b5a7a8b7b4b87a41d1f14b3a75455a918cfe13f841b59590f25c40e9` | Caller census r8 at aec1c87, its AST scanner (r8), the construction grep and the generated appendix | NON-INDEPENDENT |
| `03-census/auditlog-constructions-grep.txt` | 349 | `0e89523b84450276a3f8643ac955556456d8e7cd48567d2609b70c6cab98bf0a` | Caller census r8 at aec1c87, its AST scanner (r8), the construction grep and the generated appendix | NON-INDEPENDENT |
| `03-census/census-lexical-aec1c87.md` | 250310 | `3b2e3f5abf60f36e4071f8d15902de6ff8deca01addda02db11e55928d42e3ea` | Caller census r8 at aec1c87, its AST scanner (r8), the construction grep and the generated appendix | NON-INDEPENDENT |
| `03-census/census_scan_v2.py` | 30896 | `6088cbed11d6790768d89ebdfde58490fefba3e87bd0fb5f5dbf2a744ee3f72f` | Caller census r8 at aec1c87, its AST scanner (r8), the construction grep and the generated appendix | NON-INDEPENDENT |
| `04-evidence-b3a/COMMANDS.md` | 2694 | `b8cf477012feabb4d5730f73e7e9e6fcdcde92ce28ef7c7b8ba8b7e6a314efbb` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/SUMMARY-aec1c87.md` | 4730 | `9209e4b87a2d279fa6c59a42a3418d69c130f2c0da40e0b09d182a7b192da323` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/linux/f107-linux-evidence.sh` | 1789 | `08c0c65f950f7dc45ca78fd04c99e799363e5ece422e374fe66f6a239af64ea5` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/linux/inputs.txt` | 535 | `e03c264eb18e465b4194d99ae005d341497a4cab0d8f61d18adc6e2c66276e72` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/linux/linux-patched-writer-order-run1.txt` | 3183 | `e75bc93507b2416d5934db027fd543e2c7b10e7067df1d3bc9be1d2447830411` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/linux/linux-patched-writer-order-run2.txt` | 3183 | `cf3cb3a90a347b3671929cf551548423929d7c2b7c78a05a2a01bfbcd4b9d951` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/linux/linux-patched-writer-order-run3.txt` | 3183 | `8866ad6d991d6324d6fd3f2a530331e7d91218c89f3ccce4aeef1fff019ffe23` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/linux/linux-patched.txt` | 9944 | `8f99c25d83c73e64b44bd47ba9f446c99f131dfccf29bb6088942765328dff8d` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/linux/linux-unpatched.txt` | 8675 | `23281b783efcf528abd30c6b4b76a73f45b5b70bdc1df62ed7d8207d458acb73` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/linux/versions.txt` | 356 | `e8e08edf2689663d3409fc0813e1f9b7c20dc9746ceeec59bbd4117a6671485d` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/trace/trace-patched.txt` | 3442 | `b277de8410addbde96f1ff276a27fa23544302f5a86acba10067e1221ef96471` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/trace/trace-unpatched.txt` | 3442 | `b277de8410addbde96f1ff276a27fa23544302f5a86acba10067e1221ef96471` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/windows/DONE.txt` | 29 | `94ee911580a8a44be81b225a9e053cfd8fe603dad701a4f335521f07aecb131a` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/windows/Run-WindowsEvidence.ps1` | 1120 | `04d8ffac36372b3712162a72fd9c4a147dbed80021e7d525b60df77818aecf2c` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/windows/versions.txt` | 65 | `3c57f4e0405f9f06b851512b707076538e2d31015642ba6fd2dec3c8d745ffbd` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/windows/win-patched-from-engine.txt` | 6021 | `81c6eeb466578221bbd55728b09186c5a4572755f90b9d6b674318df82a4143c` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/windows/win-patched-writer-order-run1.txt` | 3247 | `30539acd61b4cf23500500cb9e5e3b34bfb9375c9fd3cc341c1ae0c6f166d351` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/windows/win-patched-writer-order-run2.txt` | 3247 | `ad691f55798571fd2dc23039a29c860d337eedbf6a011c3e1619b235df231f94` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/windows/win-patched-writer-order-run3.txt` | 3247 | `511c0bad534b269894f97203bc3b10585784445b696fbe657da90ec762ea53fd` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/windows/win-patched.txt` | 7530 | `237d81c8c693ae3f4d1c750961af0c2a53e8112160ff3968791ddd68c14ee1c1` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `04-evidence-b3a/windows/win-unpatched.txt` | 6130 | `fb074d61c584e83143772cad48a691440b766caf0ccc31d045c5e14a587011be` | B3-a test runs and traces at aec1c87 (Windows, official Gate B VM) | NON-INDEPENDENT |
| `05-HISTORY-POINTER.md` | 567 | `daee977ca5eeb86b6f54004031e1a5b0fc54add9cb1f7daeb87bcdaf2adc55e7` | Pointer to the superseded 87aaf21 packet | NON-INDEPENDENT |
| `COVER-BRIEF.md` | 18053 | `576963976d311a5752cbd42c0f7a8bc5406e1a2e15a8e8fa50c0cd2e4542a801` | Cover brief for Javed | NON-INDEPENDENT |

## Pinned repository references (Council B3-b): read at aec1c87, not copied

| Path at aec1c87 | SHA-256 (committed bytes) | Bytes | Git blob |
|---|---|---|---|
| `01-CORE-ENGINE/core/bootstrap.py` | `0e4c948a2c15831b532f03a054188f288503dac137bb88798997db5c6848c8d1` | 8759 | `046f45cdfcf1246c9127635526c0d1e970a0c2ca` |
| `01-CORE-ENGINE/core/route_entrypoint.py` | `1239b9a06b3b5756ec15a83066e7c8bc678d156e1a417404c21f6ba1b94709dd` | 31939 | `db8203626050378ba05447f9f2eeb6fcc4612c68` |
| `01-CORE-ENGINE/core/mission_runner.py` | `e3c059d127e01cff4374dd0353f6a668c9d7ce93cd92a659b1c00604139b2d7d` | 94572 | `491133ebf037a2d80e9da969d79fb54d107d27d7` |


AuditLog-referencing tests carried forward from the 87aaf21 manifest for interpreting the runs (bytes unchanged since 87aaf21; `test_continuous_cycle.py` holds driver calls the census lists):

| Path at aec1c87 | SHA-256 (committed bytes) | Bytes | Git blob |
|---|---|---|---|
| `01-CORE-ENGINE/tests/test_codex_cli_dispatcher.py` | `fd84339685bfbaf635a22a8ee3c3a1031e071aec3269cc1ba477e557032272e1` | 20623 | `0e911579e40d72d65c8b26838b268dfd03f0538d` |
| `01-CORE-ENGINE/tests/test_continuous_cycle.py` | `ea1027269721c72656b6228f8d89e164a3add92d5bb5940f2c464ab06f7f64c3` | 51570 | `a82e8bda4d151b9fefb36f3430649b6d6626c69a` |
| `01-CORE-ENGINE/tests/test_observation_sources.py` | `b0d47efc3e6ebd11ac1ad92a3ee1bec8ef36e4234a6ffeeb396f12f648606e0a` | 17872 | `a7f3f070dff13ad7d979d5b892a044ace580a1fc` |
| `01-CORE-ENGINE/tests/test_protected_state_registry.py` | `5f26037beff3e9c662c44e2e9eb2a1783907be3e45c68fdacfac9458da25f6a6` | 7372 | `b479ce3b9eb4af94883a3f066eb25f58bb2974ac` |
| `01-CORE-ENGINE/tests/test_route_entrypoint.py` | `304c9f2f46c9582148fd1350fb1d7e76ffdafdbb41e683ccd266533ea43c86f7` | 41415 | `ae61eb629a867b513b787a19a92ba52d7f4e3ad9` |

Hashes computed by Claude from `git -c core.autocrlf=false archive aec1c87` bytes (`git hash-object --no-filters` for the blob).
