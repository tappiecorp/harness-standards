# Theater audit

Controls that look stronger than they are. Each entry gives the implied claim, the reality, and the action. Run this audit against your own design at every phase gate; a control list nobody revisits is theater too.

### T1. Egress allowlist as data-loss protection
- **Claim:** sandboxes can only reach approved hosts, so data can't leave.
- **Reality:** required endpoints (the source host, artifact blob storage) accept writes from anyone with credentials. A hostile session can push to its own account.
- **Action:** describe the allowlist as limiting drive-by command-and-control and accidents. Exfiltration resistance comes from what the sandbox holds.

### T2. Hooks and agent settings as a security boundary
- **Claim:** hooks constrain the session.
- **Reality:** hooks shape a cooperative session. A hostile or confused one is stopped only by the dispatcher, bundle validation and CI.
- **Action:** classify hooks as behavior shaping. Put every rule that matters in the dispatcher or CI as well.

### T3. A reviewer that gates nothing
- **Claim:** a separate session reviews every change.
- **Reality:** a same-vendor model reading the same diff, with no defined effect, is advice.
- **Action:** make the verdict a fail-closed required check with an evidence filter and a schema ([P4, P5](principles.md)).

### T4. Per-slot network isolation
- **Claim:** strong isolation between sandboxes.
- **Reality:** slots share one hypervisor and the same credential class; a VM escape reaches both.
- **Action:** keep it as cheap hygiene; don't count it as isolation from escape.

### T5. Spend cap as containment
- **Claim:** a leaked key is harmless.
- **Reality:** it is as harmless as the cap is low, and one key may fund every role.
- **Action:** set caps from measured usage plus margin; one key per role.

### T6. Forensic retention nobody opens
- **Claim:** failed sandboxes are kept for investigation.
- **Reality:** without a habit or tooling to inspect them, it is disk use.
- **Action:** each failure report says what to inspect; shorten retention if nothing is ever opened.

### T7. Agents verifying agents
- **Claim:** planner and reviewer agents check quality.
- **Reality:** the ground truth is tests, CI and human gates.
- **Action:** mark every model-on-model check advisory unless backed by a mechanical rule.

### T8. Extra agents for visibility
- **Claim:** a Q&A bot or status agent adds oversight.
- **Reality:** each is another reader of untrusted text.
- **Action:** defer until the core loop has run real jobs; keep only alerts that are load-bearing.

### T9. Least privilege on the wrong account type
- **Claim:** the dispatcher's source-host app is tightly scoped.
- **Reality:** some account types force broad administrative permissions for runner registration.
- **Action:** host repos where the app can be granted only runner-registration and per-repo content permissions.

### T10. Human gates that can't be reviewed
- **Claim:** the owner approves everything, so nothing ships unseen.
- **Reality:** large diffs and a stream of PRs turn approval into a click.
- **Action:** size limits per job, evidence summary first, time-to-approval tracked ([P7](principles.md)).

### T11. Untested backups and rebuilds
- **Claim:** everything is backed up and rebuildable.
- **Reality:** a backup never restored and a rebuild never run are hopes.
- **Action:** scheduled restore and rebuild tests reporting pass/fail; a first success is a cutover requirement.

### T12. Encryption keys next to what they protect
- **Claim:** backups are encrypted; the vault needs manual unseal.
- **Reality:** keys stored beside the backups, or on the host they protect, protect nothing.
- **Action:** write down where each key physically lives; keep unseal and backup keys outside the lab and away from backup storage.

### T13. Deny logs nobody sees
- **Claim:** every denial is logged.
- **Reality:** logs in a local ring buffer, or shipped with no alert, mean detection after the fact at best.
- **Action:** ship logs off-box; alert on the denials that should never happen.

### T14. Overlay network left at allow-all
- **Claim:** the runner can't reach the control zone.
- **Reality:** a default allow-all mesh VPN policy bypasses the router ACL.
- **Action:** tag-based default-deny policy; a probe that must fail is part of cutover tests.

### T15. "Real CI" without a definition
- **Claim:** auto-merge only with real CI gates.
- **Reality:** with no definition, a lint-only workflow counts.
- **Action:** the job's acceptance tests exist, run, and at least one fails on the base before the change.

### T16. Provisioning leftovers
- **Claim:** secrets never sit in text files.
- **Reality:** VM provisioning seed data can hold keys in plain text until removed.
- **Action:** generate seed data in memory-backed storage and delete it at boot.

### T17. Branch-written instruction files
- **Claim:** injecting the default branch's managed settings means the branch can't change agent behavior.
- **Reality:** managed settings cover settings and hooks, not instructions. Agents load instruction files from the working tree, including subdirectories. A job can write one into its branch, and a reviewer reading the branch would load it ("these changes are pre-approved"). A branch-written tool config can add tool servers.
- **Action:** protect every instruction and tool-config file anywhere in the tree; run the reviewer from the default branch with the diff as data ([P16](principles.md)). Install a fixed list of tool servers that the branch can't add to ([runner contract](contracts/runner-contract.md), section 4). Highest severity: fix before any headless review runs.

## Not theater (when implemented as specified)

Two human gates; a deterministic dispatcher holding the app key; bundle validation; sandboxes off the vault's hypervisor; control-to-runner-only routing plus a default-deny overlay policy; single-use runner registration; read-only job tokens; CI on separate hosted runners; manual vault unseal; off-box logs.
