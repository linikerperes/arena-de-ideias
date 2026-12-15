# Arena de Ideias 3.0.0

Compare soluções com critérios claros e descubra quando a recomendação mudaria.

| Pedido | Propostas previstas | Cortes |
| --- | ---: | --- |
| Arena, avalie minha proposta | 24 | 24 → 12 → 6 → 3 |
| Arena Pro, compare esses planos | 48 | 48 → 24 → 12 → 6 → 3 |

## Instalação global no macOS

Requer Git e Python 3.9 ou superior. Cole o bloco no Terminal, sem sudo. Ele instala ou atualiza para o usuário atual em todos os projetos do Claude Code, Gemini CLI e Codex.

```bash
(
  set -e
  pasta=$(mktemp -d)
  git clone --depth 1 https://github.com/linikerperes/arena-de-ideias.git "$pasta/arena"
  cd "$pasta/arena"
  python3 -B test_arena.py
  python3 instalar.py
  python3 instalar.py --verificar
)
```

Reabra as sessões e peça “Arena de Ideias, informe a versão e os modos”. Use o nome completo se houver outras skills com nomes parecidos. Se um plugin antigo do catálogo local ainda estiver ativo, desative apenas essa cópia nas configurações do Codex.

O instalador copia SKILL.md e arena.py para a pasta arena-de-ideias em ~/.claude/skills, ~/.gemini/skills e ~/.agents/skills. Preserva cópias idênticas. Guarda instalações reconhecidas e diferentes em ~/.arena-backups antes de atualizar. Não substitui links simbólicos de destino nem pastas desconhecidas. Para instalar somente um aplicativo, escolha `python3 instalar.py claude`, `python3 instalar.py gemini` ou `python3 instalar.py codex` dentro do repositório.

## Arquivos e limites

- [Instruções da skill](plugins/arena-de-ideias/skills/arena-de-ideias/SKILL.md)
- [Motor Python](plugins/arena-de-ideias/skills/arena-de-ideias/arena.py)
- [Instalador](instalar.py) e [testes](test_arena.py)

O motor local registra etapas em SQLite, calcula notas e organiza confrontos, repescagem e auditoria. O coordenador solicita as propostas. A quantidade de agentes independentes depende do aplicativo. Sem delegação, o placar deve identificar perspectivas simuladas. Os testes usam dados fictícios. Não publique bases que contenham informações da tarefa.

A instalação local não altera contas na nuvem. O uso pelo navegador ou celular requer a configuração da skill no respectivo serviço.
