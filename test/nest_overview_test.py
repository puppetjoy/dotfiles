import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
UNITS = ROOT / '.config/systemd/user'
SERVICE = UNITS / 'nest-overview.service'


class OverviewTest(unittest.TestCase):
    def test_session(self):
        self.assertEqual(list(UNITS.glob('*.wants/' + SERVICE.name)),
                         [UNITS / 'sway-session.target.wants' / SERVICE.name])
        self.assertEqual((UNITS / 'sway-session.target.wants' / SERVICE.name).resolve(), SERVICE)
        for setting in ('ConditionHost=eagle', 'ConditionUser=joy', 'PartOf=sway-session.target',
                        'Restart=on-failure', 'RestartSec=30s', 'ExecStart=%h/bin/nest-overview'):
            self.assertIn(setting, SERVICE.read_text().splitlines())

    def test_launch(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            profile = home / '.local/share/nest-overview/firefox'
            profile.mkdir(parents=True)
            (home / '.config').symlink_to(ROOT / '.config')
            for name, script in {
                'curl': 'echo unexpected; exit 1',
                'sleep': 'echo wait',
                'firefox': 'printf "%s\\n" "$@"; exit "$RESULT"',
            }.items():
                path = home / name
                path.write_text('#!/bin/sh\n' + script + '\n')
                path.chmod(0o755)
            for status in (1, 0):
                run = subprocess.run([ROOT / 'bin/nest-overview'], cwd=home, timeout=5,
                                     env=dict(os.environ, HOME=directory, RESULT=str(status),
                                              PATH=directory + ':/usr/bin:/bin'),
                                     text=True, stdout=subprocess.PIPE)
                self.assertEqual(run.returncode, status)
                self.assertEqual(run.stdout.splitlines(), [
                    '--no-remote', '--profile', str(profile), '--kiosk',
                    (home / '.config/nest-overview/start.html').as_uri()])
                self.assertIn('Select Automatically', (profile / 'user.js').read_text())

    @unittest.skipUnless(shutil.which('node'), 'requires Node.js')
    def test_delayed_readiness(self):
        subprocess.run(['node', ROOT / 'test/nest_overview_test.js'], check=True, timeout=5)

    def test_navigation_guard(self):
        from unittest.mock import Mock, patch
        supervise = runpy.run_path(str(ROOT / 'bin/nest-overview'))['supervise']
        browser = Mock(pid=42)
        browser.wait.side_effect = subprocess.TimeoutExpired('firefox', 15)
        with patch('time.monotonic', side_effect=[0, 15, 90]), \
             patch('subprocess.check_output', return_value=b'{"pid":42,"name":"502"}'):
            self.assertEqual(supervise(browser), 1)
        browser.terminate.assert_called_once()

    def test_window_identity(self):
        guard = runpy.run_path(str(ROOT / 'bin/nest-overview'))['healthy']
        window = {'pid': 42, 'name': 'Nest Overview - Dashboards - Grafana — Mozilla Firefox'}
        tree = {'nodes': [{'floating_nodes': [window]}]}
        self.assertTrue(guard(tree, 42))
        self.assertFalse(guard(tree, 43))
        window['name'] = 'Reconnecting to Nest Overview — Mozilla Firefox'
        self.assertTrue(guard(tree, 42))
        for title in ('Problem loading page', '502 Bad Gateway', 'Grafana', None):
            window['name'] = title
            self.assertFalse(guard(tree, 42))


if __name__ == '__main__':
    unittest.main()