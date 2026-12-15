# Arena de Ideias 3.0.0

Compare soluções com critérios claros e descubra quando a recomendação mudaria.

| Pedido | Propostas previstas | Cortes |
| --- | ---: | --- |
| Arena, avalie minha proposta | 24 | 24 → 12 → 6 → 3 |
| Arena Pro, compare esses planos | 48 | 48 → 24 → 12 → 6 → 3 |

## Instalação global e atualização

Use uma conta comum. O comando baixa a Arena para Claude Code, Gemini CLI e Codex e verifica as três cópias. Repita para buscar a versão atual. Não precisa de Git. Os aplicativos devem ser instalados separadamente.

### Windows 10 e 11 • PowerShell

```powershell
& ([scriptblock]::Create((Invoke-RestMethod https://raw.githubusercontent.com/linikerperes/arena-de-ideias/main/instalar.ps1)))
```

O [instalador do Windows](instalar.ps1) procura Python 3.9+ com SQLite. Se necessário, tenta instalar Python 3.13 pelo WinGet para seu usuário. Sem WinGet, instale [Python para Windows](https://www.python.org/downloads/windows/) e reabra o PowerShell. Se você usa os aplicativos dentro do WSL, execute o comando de Linux no WSL.

### macOS e Linux • Terminal

```sh
curl -fsSL https://raw.githubusercontent.com/linikerperes/arena-de-ideias/main/instalar.sh | sh
```

O [instalador do Terminal](instalar.sh) usa curl e tar. Se faltar Python 3.9+ com SQLite, tenta instalá-lo com Homebrew, APT, DNF ou Pacman. No Linux, a instalação de pacotes do sistema pode pedir senha. Sem gerenciador compatível, instale Python e repita.

### Verificação

Os comandos executam scripts deste repositório. Confira os links acima se quiser revisar o código antes de executar. O instalador roda os testes antes de copiar os arquivos. Ao final, procure três mensagens de V3 verificada.

Reabra as sessões e peça “Arena de Ideias, informe a versão e os modos”. Use o nome completo se houver outras skills com nomes parecidos. Se um plugin antigo do catálogo local ainda estiver ativo, desative apenas essa cópia nas configurações do Codex.

O instalador copia SKILL.md e arena.py para a pasta arena-de-ideias em ~/.claude/skills, ~/.gemini/skills e ~/.agents/skills. Preserva cópias idênticas. Guarda instalações reconhecidas e diferentes em ~/.arena-backups antes de atualizar. Não substitui links simbólicos de destino nem pastas desconhecidas. Para instalar somente um aplicativo, escolha `python3 instalar.py claude`, `python3 instalar.py gemini` ou `python3 instalar.py codex` dentro do repositório. No Windows use `python` no lugar de `python3`.

## Arquivos e limites

- [Instruções da skill](plugins/arena-de-ideias/skills/arena-de-ideias/SKILL.md)
- [Motor Python](plugins/arena-de-ideias/skills/arena-de-ideias/arena.py)
- [Instalador](instalar.py) e [testes](test_arena.py)

O motor local registra etapas em SQLite, calcula notas e organiza confrontos, repescagem e auditoria. O coordenador solicita as propostas. A quantidade de agentes independentes depende do aplicativo. Sem delegação, o placar deve identificar perspectivas simuladas. Os testes usam dados fictícios. Não publique bases que contenham informações da tarefa.

A instalação local não altera contas na nuvem. O uso pelo navegador ou celular requer a configuração da skill no respectivo serviço.
