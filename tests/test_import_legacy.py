"""Offline regression tests for the pinned-history importer.
Run: python -B -m unittest discover -s tests -p 'test_import_legacy.py'
"""
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location(
    'acs_import_legacy', Path(__file__).resolve().parents[1] / 'tools/import_legacy.py')
IMPORTER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(IMPORTER)


def git(repo, *args):
    return subprocess.check_output(['git', *args], cwd=repo, stderr=subprocess.STDOUT).decode().strip()


def init(repo, files):
    repo.mkdir()
    git(repo, 'init', '-q', '-b', 'main')
    git(repo, 'config', 'user.name', 'ACS regression test')
    git(repo, 'config', 'user.email', 'acs-test@example.invalid')
    git(repo, 'config', 'core.autocrlf', 'false')
    for name, data in files.items():
        p = repo / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    git(repo, 'add', '.')
    git(repo, 'commit', '-qm', 'fixture')


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.source, self.dest = root / 'legacy', root / 'new'
        init(self.source, {'README.md': b'legacy readme\n', 'CAD/fixture file.step': b'initial'})
        (self.source / 'CAD/fixture file.step').write_bytes(bytes(range(256)))
        git(self.source, 'add', '.')
        git(self.source, 'commit', '-qm', 'legacy binary update')
        init(self.dest, {'README.md': IMPORTER.BOOTSTRAP_README.encode(), 'AGENTS.md': b'preserve me\n'})
        self.commit = git(self.source, 'rev-parse', 'HEAD')
        self.tree = git(self.source, 'rev-parse', 'HEAD^{tree}')
        self.initial = git(self.dest, 'rev-parse', 'HEAD')

    def invoke(self, tree=None):
        IMPORTER.import_snapshot(self.dest, str(self.source), self.commit, tree or self.tree)

    def test_merge_preserves_bytes_and_history(self):
        self.invoke()
        self.assertEqual((self.dest / 'README.md').read_bytes(), b'legacy readme\n')
        self.assertEqual((self.dest / 'CAD/fixture file.step').read_bytes(), bytes(range(256)))
        self.assertEqual((self.dest / 'AGENTS.md').read_bytes(), b'preserve me\n')
        self.assertEqual(git(self.dest, 'rev-list', '--parents', '-n', '1', 'HEAD').split()[1:],
                         [self.initial, self.commit])
        self.assertEqual(git(self.dest, 'status', '--porcelain'), '')
        head = git(self.dest, 'rev-parse', 'HEAD')
        self.invoke()
        self.assertEqual(git(self.dest, 'rev-parse', 'HEAD'), head)

    def test_dirty_tree_refused(self):
        (self.dest / 'untracked.txt').write_text('do not lose me')
        with self.assertRaisesRegex(RuntimeError, 'not clean'):
            self.invoke()
        self.assertEqual(git(self.dest, 'rev-parse', 'HEAD'), self.initial)

    def test_modified_readme_refused(self):
        (self.dest / 'README.md').write_text('new user content\n')
        git(self.dest, 'add', 'README.md')
        git(self.dest, 'commit', '-qm', 'user edit')
        head = git(self.dest, 'rev-parse', 'HEAD')
        with self.assertRaisesRegex(RuntimeError, 'Unapproved overlapping paths'):
            self.invoke()
        self.assertEqual(git(self.dest, 'rev-parse', 'HEAD'), head)
        self.assertEqual((self.dest / 'README.md').read_text(), 'new user content\n')

    def test_wrong_tree_refused(self):
        with self.assertRaisesRegex(RuntimeError, 'pinned tree'):
            self.invoke(tree='0' * 40)
        self.assertEqual(git(self.dest, 'rev-parse', 'HEAD'), self.initial)

    def test_detached_head_refused(self):
        git(self.dest, 'checkout', '--detach', 'HEAD')
        with self.assertRaisesRegex(RuntimeError, 'detached HEAD'):
            self.invoke()
        self.assertEqual(git(self.dest, 'rev-parse', 'HEAD'), self.initial)


if __name__ == '__main__':
    unittest.main()
