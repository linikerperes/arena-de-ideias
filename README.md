# Arena de Ideias 4.0.0

**Última atualização: 18/12/2026** · [Baixar esta versão](https://github.com/linikerperes/arena-de-ideias/releases/tag/v4.0.0)

Compare soluções com critérios claros e descubra quando a recomendação mudaria.

| Pedido | Agentes distintos exigidos | Cortes |
| --- | ---: | --- |
| Arena, avalie minha proposta | 24 | 24 → 12 → 6 → 3 |
| Arena Pro, compare esses planos | 48 | 48 → 24 → 12 → 6 → 3 |

## O que muda na 4.0

A Arena separa **quantos agentes participaram** de **quantas formas de resolver o problema apareceram**. Trocar o nome de uma solução não conta como outra abordagem.

1. **Distribuir as missões.** As escolas convencional, simplificação, disruptiva, inversão, interdisciplinar e experimental recebem quatro missões cada (oito na Pro). As restrições servem para explorar caminhos, não para relaxar os requisitos.
2. **Auditar sem autoria.** Um avaliador diferente dos autores recebe os textos embaralhados, identifica o mecanismo principal e registra se cada ideia é viável. O motor calcula as contagens; ele não interpreta o texto nem chama modelos.
3. **Rever as redundâncias.** Preserva-se um representante por família. Os demais autores recebem uma tentativa de mudar o mecanismo, sem criar vagas. Em ambientes que encerram as instâncias, peça a cada autor uma revisão condicional antes de liberá-lo. Registre-a no campo opcional de texto `reserva`. O motor a encaminha somente se a vaga entrar em divergência. Sem alternativa defensável, mantenha a original. Uma segunda leitura verifica as revisões. As versões substituídas ficam disponíveis na síntese.
4. **Proteger alternativas viáveis.** Antes da semifinal, até metade das vagas pode preservar líderes de famílias viáveis que estejam no máximo um ponto abaixo da nota de corte por mérito. Falha fatal continua eliminatória. Não há bônus de originalidade na semifinal ou na final.
5. **Conferir o placar.** Veja famílias totais e viáveis, concentração na maior família, pares que usam o mesmo mecanismo, revisões solicitadas e aceitas. Nenhum mínimo artificial de famílias. A classificação é editorial, não prova de qualidade.

## Um agente por proposta

Cada competidor é uma **nova instância em contexto isolado**. Um agente não pode ocupar duas vagas, mesmo em lotes diferentes. O coordenador, o juiz e o auditor não contam. Modelos iguais podem chegar a ideias parecidas.

Com quatro vagas simultâneas **para competidores**, a Arena precisa de 6 lotes de 4 agentes novos; a Pro, de 12. O coordenador aguarda as entregas, registra o lote e libera as vagas antes de convocar novos agentes. Se o serviço permitir criar só quatro competidores no total, o placar fica em **4/24 ou 4/48, coleta parcial**. Não há simulação de vagas, classificação ou vencedora até completar a coleta.

### Uso do motor

- Na coleta, `python3 arena.py BASE next --lote 4` mostra até quatro vagas pendentes, sem reservá-las. Ajuste o tamanho à capacidade disponível. Um único coordenador envia as propostas via `submit`; cada envio aceito registra um lote. Use `status` para ver quantos agentes foram declarados, o tamanho dos lotes e quantos faltam. Retome a mesma base sem repetir os IDs aceitos.
- Em cada proposta, o coordenador registra `origem` (ID real da instância, sem o número do lote) e `isolado: true` somente após conferir a criação e a entrega. O motor rejeita origens repetidas, o marcador `local` e a falta de confirmação de isolamento. Ele não cria agentes nem autentica sozinho as chamadas do aplicativo.
- Após a coleta, `next` abre `mapa`. Envie por código anônimo os campos `auditor`, `familia` (chave estável), `mecanismo`, `viavel` (booleano) e `forca` (0–10). Use um único avaliador por mapa, distinto dos autores. Nunca lhe passe o histórico ou as escolas.
- Em `divergencia`, por ID solicitado, envie `origem` do mesmo autor, `tese`, `premissa`, `teste` e `motivo`. Em `remapa`, use os campos do primeiro mapa, reaproveite o catálogo para mecanismos conhecidos e mantenha os rótulos dos representantes. Sem redundância o motor segue direto à crítica. Os mapas são avaliações, não uma comparação de palavras-chave.
- Bases anteriores à 4.0 permitem apenas `status` e `export` com este motor. Inicie outra base para a 4.0; para concluir uma rodada anterior, use o motor compatível com ela.

### Recursos mantidos da versão 3.1.0

- **Resgate das eliminadas.** O juiz pode apontar até duas contribuições úteis por proposta. O motor envia à síntese as contribuições das propostas eliminadas, com o ID e a rodada de origem. A síntese explica o que aproveitou ou descartou.
- **Compreensão às cegas.** Uma pessoa ou um agente isolado tenta executar uma tarefa usando somente a entrega, sem dicas de quem a criou. Se faltar uma instrução essencial, a solução volta para correção e novo teste. Um resultado inconclusivo mantém a aprovação pendente. Uma simulação por agente não equivale a um teste com pessoas.

Para conferir a versão instalada, pergunte **“Arena de Ideias, qual é sua versão e a data da última atualização?”** No macOS ou Linux, confira o motor do Codex com `python3 ~/.agents/skills/arena-de-ideias/arena.py --version`.

## Instalação pelo celular

**Comece pelo iPhone ou Android, mesmo que nunca tenha usado a Arena no computador.** Abra esta página no Safari ou Chrome e escolha o serviço que você usa. Cada conta tem sua própria instalação. Você não precisa de Terminal, Python nem de uma conta no GitHub.

### Qual arquivo baixar?

- **Gemini e ChatGPT** — [Baixar SKILL.md](https://github.com/linikerperes/arena-de-ideias/releases/latest/download/SKILL.md) com as instruções da Arena.
- **Claude** — [Abrir a versão mais recente](https://github.com/linikerperes/arena-de-ideias/releases/latest). Em **Assets**, toque no arquivo que começa com `arena-de-ideias-skill-` e termina em `.zip`. Mantenha o ZIP fechado. Ignore os arquivos **Source code**.

Se aparecer uma prévia, use **Compartilhar → Salvar em Arquivos** no iPhone ou **Baixar** no Android. Procure o arquivo em **Downloads**. Confira o conteúdo antes de importar.

### ChatGPT

1. Entre no [ChatGPT](https://chatgpt.com/) pelo navegador e abra **Plugins → Skills (Habilidades)**.
2. Selecione **Adicionar → Enviar do computador**. Se o seletor de arquivos abrir, escolha `SKILL.md` em **Downloads**. Se a interface exigir um pacote, use o ZIP da skill indicado acima.
3. Aguarde a análise e confira se **Arena de Ideias** aparece na lista de habilidades instaladas.

O envio pelo celular depende da conta, das permissões e da interface. Se o menu não aparecer, tente **Solicitar site para computador** no navegador. Se a opção continuar ausente, consulte a [ajuda do ChatGPT](https://help.openai.com/pt-br/articles/20001066-skills-in-chatgpt) ou use a alternativa no fim desta seção.

### Gemini

1. Abra [Habilidades do Gemini](https://gemini.google.com/customize/skills) **no navegador**. O envio de arquivos para criar uma habilidade é feito na versão web.
2. Toque em **Criar → Fazer upload** e escolha `SKILL.md`.
3. Confira o nome `arena-de-ideias`, salve e abra uma conversa na mesma conta Google.

[Ajuda do Gemini](https://support.google.com/gemini/answer/17094296?hl=pt-BR)

### Claude

1. Entre em [Plugins do Claude](https://claude.ai/plugins) pelo navegador.
2. Toque em **Adicionar → Fazer upload de plugin**, selecione o ZIP da Arena e confirme o envio.
3. Confira se a Arena aparece como **Adicionada**. Se a conta mostrar **Personalizar**, procure **Skills → + → Criar skill → Fazer upload**.

Se a função estiver indisponível, confira **Configurações → Capacidades → Criar e editar arquivos** e as permissões da conta. A interface móvel pode variar. [Ajuda do Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

### Como testar

Abra uma nova conversa na mesma conta e envie um dos pedidos abaixo.

> Arena, compare oferecer 10% de desconto ou frete grátis em uma venda de R$ 200 com frete de R$ 15.

> Arena Pro, avalie a mesma decisão considerando margem, conversão e recompra.

Confira o placar. São obrigatórios 24 ou 48 autores distintos. Sem suporte à criação de agentes isolados, a Arena informa a limitação e não conclui o torneio. O arquivo `SKILL.md` sozinho fornece as instruções. O ZIP também inclui o motor Python, cuja execução depende dos recursos disponíveis.

**Sem a opção de instalar?** Anexe o arquivo `SKILL.md` a uma conversa ou cole o conteúdo e escreva “Use estas instruções da Arena de Ideias para avaliar meu pedido”. Isso vale apenas para aquela conversa.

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

Os comandos executam scripts deste repositório. Confira os links acima se quiser revisar o código antes de executar. O instalador roda os testes antes de copiar os arquivos. Ao final, confira a versão, a data da atualização e a confirmação de cada uma das três cópias.

Reabra as sessões e peça “Arena de Ideias, informe a versão e os modos”. Use o nome completo se houver outras skills com nomes parecidos. Se um plugin antigo do catálogo local ainda estiver ativo, desative apenas essa cópia nas configurações do Codex.

O instalador copia SKILL.md e arena.py para a pasta arena-de-ideias em ~/.claude/skills, ~/.gemini/skills e ~/.agents/skills. Preserva cópias idênticas. Guarda instalações reconhecidas e diferentes em ~/.arena-backups antes de atualizar. Não substitui links simbólicos de destino nem pastas desconhecidas. Para instalar somente um aplicativo, escolha `python3 instalar.py claude`, `python3 instalar.py gemini` ou `python3 instalar.py codex` dentro do repositório. No Windows use `python` no lugar de `python3`.

## Arquivos e limites

- [Instruções da skill](plugins/arena-de-ideias/skills/arena-de-ideias/SKILL.md)
- [Motor Python](plugins/arena-de-ideias/skills/arena-de-ideias/arena.py)
- [Instalador](instalar.py) e [testes](test_arena.py)

O motor local registra etapas em SQLite, calcula notas e organiza confrontos, repescagem e auditoria. O coordenador confere as instâncias no aplicativo. A regra de autoria vale também sem o motor Python. Os testes usam dados fictícios. Não publique bases que contenham informações da tarefa.

A instalação local não altera contas na nuvem. O uso pelo navegador ou celular requer a configuração da skill no respectivo serviço.
