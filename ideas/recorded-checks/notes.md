# Let the runner record the checks, not the author

The source is Witness, an open-source tool from the in-toto project that records build steps and checks the records later.
These notes say what it does, then what we would do differently. We would use none of its code.

## What we read

Both repositories use the Apache 2.0 license.

- `github.com/in-toto/go-witness` at commit `c8087d9ee05872063bf20494286b0594e6ff9d61`: the file `attestation/commandrun/commandrun.go`, in full.
- `github.com/in-toto/witness` at commit `1eaafd56616bdf6c136e80ab92a9a0944e6c0ced`: the page `docs/concepts/policy.md`, in full.

We did not read the signing code, the verifier or the rest of either repository, and we ran nothing. What the policy page says about verification is its own claim. We have not checked it against the code.

## What the source does

- The recorder starts the command itself. It saves the command, its output and its exit code. Nobody types the result in.
- The policy page describes a signed policy. It lists the steps that must have a record and who is trusted to sign each one. Records with a bad signature are not used.
- A policy can hold rules about a record. One sample rule refuses an exit code other than zero. Another refuses a command other than the expected one.
- The recorder file doesn't separate the recorder from the command: it starts the command as an ordinary child process. Keeping the signing key away from that command is left to whoever sets it up.

## The gap

P2 says that done is computed and never declared. P8 asks for exact commands with exit codes. But the author's session writes those exit codes into its own handoff.
Two lines of the definition of done then rest on them:

- **Line 5:** the dispatcher reads the baseline results from the handoff.
- **Line 7:** the dispatcher reads each required check, with its command and exit code, from the handoff.

The schema checks that an exit code is a number. Nothing checks that the command ran.
Line 6 (acceptance tests) and line 10 (CI after a rebase) already run in CI. They cover line 7 only if CI happens to run every check that the skill requires. No rule says that it must.

We have not seen a false result here, because no headless jobs run yet.

## The idea in short

The author still runs the checks while it works. Those results help it, but they pass no gate.
After the dispatcher has validated the bundle and pushed the branch, CI runs every required check again in clean jobs, on the base and on the head.
The dispatcher reads the results from the source host and computes done from them.

From the source we take three things: the code that starts a command is the code that records its result, required records are listed in advance, and a missing record is a failure.
We leave out signing. The author holds no write credential for the source host, so it can't write a result there. A signature would add a key to protect and gain nothing for these two lines.

Everything from here on is our own design.

## Rules

1. **The list comes from the default branch.** Each skill's config lists its required checks: an ID, the exact command, and the files that define the check, such as its script and settings. CI and the dispatcher read the list from the default branch, never from the bundle. An empty or unreadable list fails.
2. **One clean job per check and commit.** CI runs each check in its own disposable job, once on the dispatched base commit and once on the head. The jobs hold no secrets and have a read-only token. They restore no files or caches that the author's sandbox or the branch produced.
3. **The source host's result counts.** Nothing that a job prints or writes is used as its result. The dispatcher asks the source host how each job ended, and accepts the answer only if the workflow, the check ID and the commit are the expected ones.
4. **Missing means not done.** On the head, every check must have passed. On the base, every check must have finished, and may have failed: that is what a baseline shows. A job that was skipped, cancelled, timed out or never started counts as missing. If the source host can't be reached, the job waits until its time limit and is then BLOCKED (P17).
5. **The author's numbers pass nothing.** The handoff keeps its current fields, and a check listed there as unverified still blocks. If the handoff says that a check passed on the head and CI says that it failed, the CI result stands. Code logs the mismatch and counts it per skill.
6. **A job can't change its own checks.** The dispatcher rejects a bundle that touches a file which the list names, as it already does for CI workflow files (line 4). Such a change goes in its own pull request.

No existing gate is removed. Lines 5 and 7 keep what they ask of the handoff and gain the CI result.

## How code would test it

A script replaces the author. All of these must pass before the first real run.

| Rule | Test | Expected |
|---|---|---|
| 1 | Remove a check from the list in the bundle; empty the list on the default branch | the check still runs; the job fails |
| 2 | Leave a file and a cache entry behind in the author's sandbox; look for a secret from inside a check | neither is present; none is found |
| 3 | Have a failing check print "passed" and write a fake result file; offer a passing result from another commit or workflow | failed; not accepted |
| 4 | Cancel a job; let one time out; fail a check on the base only | not done; not done; the base failure is recorded and doesn't block |
| 5 | Hand in exit code 0 for a check that fails, and for one that was never run | BLOCKED both times, and a mismatch is logged for the first |
| 6 | Change a check's settings file so that it always passes | the bundle is rejected |

## Why not something smaller or different

- **Sign the results inside the author's sandbox,** as the source does. The key and the recorder would sit in the zone that we treat as hostile. Whoever controls that sandbox could sign anything.
- **A separate recorder outside the sandbox.** It is a new component with its own access to protect. CI already exists and already runs lines 6 and 10.
- **Rely on lines 6 and 10 as they are.** They don't say which checks CI must run, so a required check could exist only in the handoff.

## What it does not protect against

- Code under test can make its own check pass, for example by detecting that it is being tested. A true record of a weak check is still a weak check.
- Rule 6 covers only the files that the list names. If a check reads its settings from a file that many jobs need to edit, such as a package manifest, the command should use its own settings file instead.
- It doesn't keep the author from editing the acceptance tests. That is a separate idea.
- Someone with write access to the source host could post a false result there. Rule 3 makes that harder and doesn't rule it out. Authors have no such access.
- It relies on the source host to report honestly how a job ended.
- A check that sometimes fails by chance can block good work. The author can't start a check again. The owner can, and the source host keeps each attempt.
- A check that can't run in CI, for example because it needs special hardware, stays unverified, so the job isn't done. An exception needs its own ADR.

## Cost

- No new component, agent, model call or key. The dispatcher's existing access must include reading job results.
- CI time: each required check runs twice more per job. We have not measured it. The base runs matter only for the baseline, and could later be shared between jobs that start from the same commit.
- A failure shows up after the pull request is opened, not before. The author's own runs still catch most honest mistakes earlier.

## Not part of this idea

- Restoring the approved tests before they are run. It is a separate idea.
- Storing results for the long term, or proving them to someone outside the project. Signed records would help there.

Nothing is built now. No dispatcher exists yet, so the standards would describe the rule and a project would build it with its dispatcher.
Changing the definition of done needs an ADR, and that ADR needs its own review.
