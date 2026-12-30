import subprocess
import sys


def fails(worktree, test):
    return subprocess.run(["pytest", "-q", test], cwd=worktree).returncode == 1


def main(base_worktree, added_tests):
    if not added_tests:
        print("no added tests")
        return 1
    if any(fails(base_worktree, t) for t in added_tests):
        return 0
    print("every added test already passes on the base commit")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2:]))
