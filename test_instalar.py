import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import instalar

class Installer(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.home = Path(t.name) / 'Usuário com espaços'
        self.home.mkdir()
        self.dest = self.home / '.claude' / 'skills' / instalar.NAME

    def cli(self, *args, success=True):
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        run = subprocess.run([sys.executable, '-X', 'utf8', '-B', instalar.__file__, *args],
                             capture_output=True, env=env)
        self.assertEqual(run.returncode == 0, success, run.stdout + run.stderr)

    def test_install_and_repeat(self):
        self.cli('--verificar', success=False)
        self.cli()
        self.cli()
        self.cli('--verificar')
        for root in instalar.TARGETS.values():
            for name in instalar.FILES:
                self.assertEqual((self.home/root/'skills'/instalar.NAME/name).read_bytes(),
                                 (instalar.SOURCE/name).read_bytes())
        self.assertFalse((self.home/'.arena-backups').exists())

    def test_backup(self):
        self.cli('claude')
        self.assertFalse((self.home/'.agents').exists())
        md = self.dest/'SKILL.md'
        old = md.read_bytes() + 'revisão'.encode()
        md.write_bytes(old)
        self.cli('claude', '--verificar', success=False)
        self.cli('claude')
        self.cli('claude','--verificar')
        self.assertEqual(next((self.home/'.arena-backups').glob('*/claude/SKILL.md')).read_bytes(),old)

    def test_unknown(self):
        self.dest.mkdir(parents=True)
        md = self.dest/'SKILL.md'
        md.write_text('name: arena-de-ideias-outro')
        self.cli('claude',success=False)
        self.assertEqual(md.read_text(),'name: arena-de-ideias-outro')

    def test_symlink(self):
        self.dest.parent.mkdir(parents=True)
        try:
            self.dest.symlink_to(self.home,target_is_directory=True)
        except OSError:
            self.skipTest('Symlinks indisponíveis')
        self.cli('claude', success=False)
        self.assertTrue(self.dest.is_symlink())
