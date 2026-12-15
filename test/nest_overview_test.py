import os
from pathlib import Path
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
                'curl': 'if ! test -e offline; then touch offline; exit 6; fi; echo "400 No required SSL certificate was sent"',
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
                self.assertEqual(run.stdout.splitlines(), (['wait'] if status else []) + [
                    '--no-remote', '--profile', str(profile), '--kiosk',
                    'https://grafana-eagle.eyrie/d/nest-overview/nest-overview?kiosk&refresh=1m'])
                self.assertIn('Select Automatically', (profile / 'user.js').read_text())


if __name__ == '__main__':
    unittest.main()
