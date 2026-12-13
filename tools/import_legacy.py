#!/usr/bin/env python3
"""Import the pinned ACS history, not a reconstructed approximation.

Requires Git, a clean working tree, and access to the public legacy repo.
Creates a local merge commit only. Never pushes or force-updates a ref.
"""
import argparse
import subprocess
from pathlib import Path

SOURCE = "https://github.com/sylin-org/artisan-cartridge-system.git"
COMMIT = "48c563a9c4f855c2029a17d9ff384e2adf9c1088"
TREE = "895178ed0fc8e445d08b34dab8508e6cbc81f0fa"
BOOTSTRAP_README = "# Artisan Cartridge System (ACS)\n\n**Computing, assembled by you.**\n\nACS is a modular physical standard for repairable, printable desktop compute cartridges. This is the new engineering workspace, prepared for Codex.\n\n## Start here\n\n- [Agent engineering contract](AGENTS.md)\n- [Engineering onboarding and baseline import](docs/engineering/START_HERE.md)\n- [Prioritized engineering backlog](docs/engineering/BACKLOG.md)\n- [Evidence and acceptance protocol](docs/engineering/VALIDATION.md)\n- [First Codex task](docs/engineering/CODEX_FIRST_TASK.md)\n\n## Bootstrap status\n\nThe existing engineering history and CAD artifacts are preserved in [artisan-cartridge-system](https://github.com/sylin-org/artisan-cartridge-system/tree/48c563a9c4f855c2029a17d9ff384e2adf9c1088). This repository is initialized with development instructions, not yet the imported engineering snapshot. Run the pinned import described in START_HERE before modifying CAD. The import will replace this bootstrap README with the original project README and retain these instructions.\n\nF1 is the first physical target. No design is released for production, no printer purchase is authorized, and no physical qualification is claimed. License selection remains pending.\n"

def git(repo, *args, check=True):
    result = subprocess.run(["git", *args], cwd=repo, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, check=False)
    if check and result.returncode:
        raise RuntimeError(f"git {' '.join(args)} failed: "
                           f"{result.stderr.decode(errors='replace').strip()}")
    return result

def output(repo, *args):
    return git(repo, *args).stdout.decode().strip()

def entries(repo, treeish):
    # NUL separators keep spaces and non-ASCII filenames unambiguous.
    result = {}
    for item in git(repo, "ls-tree", "-r", "-z", treeish).stdout.split(b"\0"):
        if not item:
            continue
        meta, path = item.split(b"\t", 1)
        mode, kind, sha = meta.split()
        result[path] = (mode, kind, sha)
    return result

def import_snapshot(repo, source=SOURCE, commit=COMMIT, tree=TREE):
    repo = Path(repo).resolve()
    if git(repo, "status", "--porcelain", "--untracked-files=all").stdout.strip():
        raise RuntimeError("Working tree is not clean. Commit or stash changes first.")
    if git(repo, "symbolic-ref", "--quiet", "HEAD", check=False).returncode:
        raise RuntimeError("Check out a working branch; detached HEAD is not supported.")
    if git(repo, "merge-base", "--is-ancestor", commit, "HEAD", check=False).returncode == 0:
        print("Pinned history is already an ancestor; no merge needed.")
        return
    git(repo, "fetch", "--no-tags", source, commit)
    if output(repo, "rev-parse", "FETCH_HEAD") != commit:
        raise RuntimeError("Fetched commit does not match the pinned revision.")
    if output(repo, "rev-parse", f"{commit}^{{tree}}") != tree:
        raise RuntimeError("Fetched tree does not match the pinned tree.")
    old = entries(repo, commit)
    new = entries(repo, "HEAD")
    conflicts = [p for p in old.keys() & new.keys() if old[p] != new[p]]
    allowed_readme = (conflicts == [b"README.md"]
                      and git(repo, "show", "HEAD:README.md").stdout
                      == BOOTSTRAP_README.encode("utf-8"))
    if conflicts and not allowed_readme:
        raise RuntimeError("Unapproved overlapping paths: "
                           + ", ".join(p.decode(errors="replace") for p in conflicts))
    # No automatic conflict resolution except the exact known bootstrap README.
    merge = git(repo, "merge", "--no-ff", "--no-commit", "--allow-unrelated-histories",
                commit, check=False)
    if merge.returncode:
        unresolved = git(repo, "diff", "--name-only", "--diff-filter=U", "-z").stdout
        if not (allowed_readme and unresolved == b"README.md\0"):
            raise RuntimeError("Unexpected merge failure/conflict. Inspect git status; "
                               "if a merge is in progress, git merge --abort is available. "
                               + merge.stderr.decode(errors="replace"))
        git(repo, "checkout", "--theirs", "--", "README.md")
        git(repo, "add", "--", "README.md")
    staged = entries(repo, output(repo, "write-tree"))
    mismatch = [p for p, item in old.items() if staged.get(p) != item]
    lost = [p for p, item in new.items() if p not in old and staged.get(p) != item]
    if mismatch or lost:
        raise RuntimeError("Import verification failed; do not commit. "
                           f"Legacy mismatches={mismatch!r}, lost bootstrap paths={lost!r}. "
                           "Inspect and use git merge --abort if needed.")
    git(repo, "commit", "-m", "Import pinned ACS engineering history and artifacts")
    if git(repo, "merge-base", "--is-ancestor", commit, "HEAD", check=False).returncode:
        raise RuntimeError("Post-commit ancestry verification failed.")
    print(f"Verified {len(old)} legacy paths byte-for-byte, preserved bootstrap files.")
    print("Merge commit:", output(repo, "rev-parse", "HEAD"))
    print("Local commit only; review and push the authorized branch separately.")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    repo = output(Path.cwd(), "rev-parse", "--show-toplevel")
    import_snapshot(repo)

if __name__ == "__main__":
    main()
