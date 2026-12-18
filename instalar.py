"""Instala a Arena para o usuário atual. Python 3.9+, sem dependências."""
import argparse
import os
import platform
import sys
from pathlib import Path
import shutil
import tempfile
import uuid

NAME = 'arena-de-ideias'
SOURCE = Path(__file__).resolve().parent / 'plugins' / NAME / 'skills' / NAME
TARGETS = {'claude': '.claude', 'gemini': '.gemini', 'codex': '.agents'}
FILES = ('SKILL.md', 'arena.py')
HEADING = '# Arena de Ideias '
RELEASE = next((line.removeprefix(HEADING).strip()
                for line in (SOURCE / 'SKILL.md').read_text(encoding='utf-8').splitlines()
                if line.startswith(HEADING)), 'sem versão declarada')


def install(home, app, verify=False):
    dest = home / TARGETS[app] / 'skills' / NAME
    if dest.is_symlink() or getattr(dest, 'is_junction', lambda: False)() or (dest.exists() and not dest.is_dir()):
        raise ValueError(f'Destino personalizado preservado em {dest}')
    if all((dest / f).is_file() and (dest / f).read_bytes() == (SOURCE / f).read_bytes() for f in FILES):
        print(f'{app} - Arena {RELEASE} verificada em {dest}')
        return
    if verify:
        raise ValueError(f'Instalação ausente ou diferente em {dest}')
    if dest.exists():
        md = dest / 'SKILL.md'
        if not md.is_file() or 'name: arena-de-ideias' not in md.read_text(encoding='utf-8').splitlines()[:8]:
            raise ValueError(f'Pasta desconhecida preservada em {dest}')
    dest.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / NAME
        stage.mkdir()
        for f in FILES:
            shutil.copyfile(SOURCE / f, stage / f)
        if dest.exists():
            backup = home / '.arena-backups' / uuid.uuid4().hex / app
            backup.parent.mkdir(parents=True, mode=0o700)
            dest.rename(backup)
            print(f'Cópia anterior em {backup}')
        try:
            stage.rename(dest)
        except OSError:
            if backup:
                backup.rename(dest)
            raise
    print(f'{app} - Arena {RELEASE} instalada em {dest}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('apps', nargs='*', help='claude gemini codex (padrão: todos)')
    parser.add_argument('--verificar', action='store_true')
    args = parser.parse_args()
    if set(args.apps) - TARGETS.keys():
        parser.error('Use claude, gemini ou codex')
    if hasattr(os, 'geteuid') and os.geteuid() == 0:
        parser.error('Execute sem sudo')
    if sys.version_info < (3, 9):
        parser.error('Use Python 3.9 ou superior')
    print(f'Arena {RELEASE} | {platform.system()} | Python {platform.python_version()}')
    failed = False
    for app in dict.fromkeys(args.apps or TARGETS):
        try:
            install(Path.home(), app, args.verificar)
        except (ValueError, OSError) as exc:
            print(f'{app} - {exc}')
            failed = True
    raise SystemExit(int(failed))
