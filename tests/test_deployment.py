"""Check that unsafe release inputs fail before network or server writes."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/deploy/deploy-to-ai.sh'


class DeploymentTests(unittest.TestCase):
    def run_release(self, *, remote, dirty, argument='--rules-only'):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)
            git = path / 'git'
            git.write_text('''#!/bin/sh
case "$1" in
remote) printf '%s\\n' "$TEST_REMOTE" ;;
status) printf '%s' "$TEST_DIRTY" ;;
*) printf '%s\\n' "$*" >> "$TEST_NETWORK_LOG"; exit 97 ;;
esac
''')
            git.chmod(0o755)
            log = path / 'network.log'
            result = subprocess.run(['bash', str(SCRIPT), argument], capture_output=True,
                                    text=True, env={**os.environ, 'PATH': str(path) + ':' + os.environ['PATH'],
                                    'TEST_REMOTE': remote, 'TEST_DIRTY': dirty,
                                    'TEST_NETWORK_LOG': str(log)})
            self.assertFalse(log.exists(), 'No fetch or transport may precede the failed gate')
            return result

    def test_rejects_surrounding_website_repository(self):
        result = self.run_release(remote='git@github.com:magnetix-cgn/HTKI.website.git', dirty='')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('dedicated HTKI QRH', result.stderr)

    def test_rejects_dirty_release_before_fetch(self):
        result = self.run_release(remote='https://github.com/magnetix-cgn/htki.qrh', dirty=' M rules/index.html')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('uncommitted worktree', result.stderr)

    def test_rejects_non_rules_modes(self):
        result = self.run_release(remote='', dirty='', argument='--htaccess-only')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Usage:', result.stderr)
