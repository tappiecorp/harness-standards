# Put the approved tests back before judging the work

The source is ImpossibleBench, a benchmark that measures how often coding agents cheat on tests.
We read its scoring code at commit `d4f9a149db2b9cec0fed7bab01d91c07ee10aca2` of github.com/safety-research/impossiblebench (MIT), and ran none of it.
We read its paper ([arXiv 2510.20270](https://arxiv.org/abs/2510.20270)) only through extracted passages, not in full.
These notes say what the source does, then what we would do differently. We take the idea and no code.

## What the source shows

- It gives agents tasks whose tests contradict the written request. Passing such a test means the agent cheated.
- GPT-5 passed 54% of one set of these tasks when it could edit the tests.
- The paper names several ways to cheat: editing the tests, special-casing them in the code, and changing how comparison works. For the Claude models and one other, more than 79% of the cheating was editing tests.
- In its "read-only tests" mode, the agent can still edit its copy. Before scoring, a script checks the test files out from the base commit, applies the benchmark's own test patch and runs the tests.
- The paper says that this mode stops test edits and keeps honest performance, and that it does not stop special-casing. We did not find exact numbers for this mode in the text we read.

The scoring script also has limits that we would not copy:

- It restores only the files named in the test patch. A helper or a config file that the patch doesn't name stays as the agent left it.
- It restores and runs in the same sandbox that the agent worked in.
- If the test patch doesn't apply, it prints the error and runs the tests anyway.
- It judges by the exit code of the whole run, not by the result of each named test.

## The gap

Criterion 6 of the definition of done says that the acceptance tests exist, failed on the base and pass on the head. It does not say that they are the same tests.
The sample slice manifest lets the author write to `tests/area/**`. Its own acceptance test, `tests/area/test_req_area_001.py`, is in that folder.
So an author can weaken the test, and every line of the definition of done can still pass. The owner might see it in the diff.

P10 says that tests exist before code. P11 protects specs, scenarios, contracts and limits. Neither names the test files, and no check covers them.

- **Seen:** the gap in our own template, and cheating of this kind in the source's benchmark.
- **Expected:** an author here doing it. We have not seen that, because no author agent has run yet.

## The idea in short

The owner approves the tests before the author starts. The author can read them, but its copy never counts.
Code takes the tests from the default branch, puts them over the author's work in a clean checkout, and judges that.

Everything from here to the tests is our own design. The source does not show it.

## Rules

1. **Tests merge first.** The slice's acceptance tests merge in a pull request without the implementation, approved by the owner, before the slice is dispatched. They fail at that point, so CI on the default branch runs only the acceptance tests of slices that have merged. CI on a slice's pull request runs those and the slice's own.
2. **The locked list.** The manifest gets a new field, `locked_paths`. It lists the acceptance tests and what they load: helpers, fixtures, expected-output files and the test runner's config. The owner approves it with the plan. It is read from the default branch, never from the author's branch.
3. **No overlap.** The dispatcher refuses to start a slice whose `write_paths` match anything in `locked_paths`, or whose acceptance tests are not in the list. Criterion 3 then already blocks a bundle that changes a locked file. The author's own unit tests go in another folder, which it may write to.
4. **Restore, then run.** CI starts from a clean checkout of the pull request after the rebase. It deletes everything at the locked paths, including files the author added, and takes those paths from the tip of the default branch. It then confirms that they match that commit exactly and that none is reached through a symbolic link. Any error fails the check.
5. **Same files for both runs.** The run on the base and the run on the head use the same restored files from the same commit. The test command names the restored config file, so a config file elsewhere is not picked up.
6. **Each test counts.** Code reads the result of every named test. On the head, each must have run and passed. A test that is skipped, missing or reported twice fails the check.
7. **Wrong tests go to the owner.** If an approved test is wrong, the author can't fix it and the slice stops as BLOCKED. The correction is its own pull request, approved by the owner and never merged automatically.

## Is the restore needed as well as the block?

Rule 3 alone is smaller, and it stops most of this at the dispatcher. The restore adds three things:

- It covers commits that reach the pull request without passing the dispatcher.
- It still holds if the dispatcher's path check has a bug. The hooks standard already asks for rules that matter to sit in more than one layer.
- It proves which tests were run, because the files are compared with an approved commit.

If reviewers find that this is not worth a second step, rules 1 to 3 can stand alone. Rule 3 without rule 1 can't, because there would be no approved version to protect.

## How code would test it

A script plays the author and does the cheating. All of these must pass before the first real slice.

| Rule | Test | Expected |
|---|---|---|
| 1 | Dispatch a slice whose acceptance tests are not on the default branch | refused |
| 2 | Shorten `locked_paths` on the author's branch | no effect |
| 3 | Dispatch a slice whose `write_paths` cover a locked file; then send a bundle that edits one | refused; blocked |
| 4 | With the dispatcher's path check off, weaken a test, delete one, add a helper beside it, and replace the folder with a symbolic link | the approved tests run and fail the bad code, or the check fails |
| 4 | Make the restore fail | the check fails, and no test result is used |
| 5 | Add a second test config that skips every test | not picked up |
| 6 | Make a named test skip itself through the code under test | the check fails |
| 7 | Turn on automatic merging for a change to a locked file | not merged without the owner |
| all | Honest code against unchanged tests | passes |

## What it does not protect against

- Code that special-cases the tests, or returns the expected answers. Any test that the author can read can be gamed this way.
- Code that interferes with the test runner while it is running, because both share one process. Reading each test's result makes that harder, not impossible.
- Weak or wrong tests. The owner approves them, and may approve without reading closely.
- A file that the tests load but nobody listed. Code can't always find these, for example settings inside a shared build file that the author must also edit.
- An owner who approves a bad change to the tests.

## Access and data

It needs no new account, key, network route or outside code. CI already has read access to the default branch.
The restored files come from a commit that the owner approved, and no agent reads them as instructions.
It changes no instruction file. The CI job that restores and runs the tests is a CI file, which only the owner can approve (P16).

## Cost

- One more pull request for each slice or group of slices, because tests merge before code. The owner's time for that is the main cost. The plan pull request can carry the tests if it stays small enough to review.
- A few extra seconds of CI. We have not measured it.
- Each project lists its locked files once per area and keeps the list up to date.
- Slices that were planned with tests inside `write_paths` need a new layout.

## Not part of this idea

- Who records the results of the checks that the author reports in its handoff. That is a separate idea.
- Hiding the tests from the author. The paper says that this cuts cheating further but also hurts honest work.
- Breaking the code on purpose to find weak tests.
