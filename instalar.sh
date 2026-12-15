#!/bin/sh
(
set -eu
system=$(uname -s)
case "$system" in Darwin|Linux) ;; *) echo "No Windows, use instalar.ps1." >&2; exit 1;; esac
if [ "$(id -u)" = 0 ]; then echo 'Execute como usuário comum, sem sudo.' >&2; exit 1; fi
usable() { "$1" -c 'import sys,sqlite3; assert sys.version_info >= (3,9)' >/dev/null 2>&1; }
py=python3
if ! usable "$py"; then
    echo 'Procurando Python 3.9+ com SQLite...'
    if command -v brew >/dev/null; then
        brew install python
        py="$(brew --prefix)/bin/python3"
    elif [ "$system" = Darwin ]; then
        echo 'Instale Python em https://www.python.org/downloads/macos/ ou as ferramentas da Apple com xcode-select --install e repita.' >&2
        exit 1
    elif command -v apt-get >/dev/null; then
        sudo apt-get update
        sudo apt-get install -y python3
    elif command -v dnf >/dev/null; then
        sudo dnf install -y python3
    elif command -v pacman >/dev/null; then
        sudo pacman -S --needed python
    else
        echo 'Instale Python 3.9+ com SQLite pelo gerenciador do sistema e repita.' >&2
        exit 1
    fi
fi
usable "$py" || { echo 'É necessário Python 3.9+ com SQLite.' >&2; exit 1; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
curl -fsSL --retry 2 https://codeload.github.com/linikerperes/arena-de-ideias/tar.gz/refs/heads/main -o "$tmp/arena.tar.gz"
tar -xzf "$tmp/arena.tar.gz" -C "$tmp"
cd "$tmp/arena-de-ideias-main"
"$py" -X utf8 -B -m unittest discover -s . -p 'test_*.py'
"$py" -X utf8 -B instalar.py
"$py" -X utf8 -B instalar.py --verificar
)
