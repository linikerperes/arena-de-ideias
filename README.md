# Arena de Ideias 4.2.0

**Última atualização: 19/12/2026** · [Baixar esta versão](https://github.com/linikerperes/arena-de-ideias/releases/tag/v4.2.0) · [Ver na página das skills](https://www.liniker.site/skills#arena-de-ideias)

A Arena é uma skill que põe 24 propostas para disputar a mesma pergunta. Um agente de IA escreve cada proposta sem ver as outras. Elas recebem críticas, são revistas e vão sendo cortadas até sobrar uma. Você recebe a solução escolhida, o placar e o que ainda falta verificar.

Use quando houver mais de um caminho e errar sair caro: como vender um produto, qual projeto tocar primeiro, que preço testar. Para comparar dois preços com frete, a [Atalho](https://github.com/linikerperes/atalho) basta.

| Pedido | Agentes distintos exigidos | Cortes |
| --- | ---: | --- |
| Arena, avalie minha proposta | 24 | 24 → 12 → 6 → 3 |
| Arena Pro, compare esses planos | 48 | 48 → 24 → 12 → 6 → 3 |

## Antes de instalar

**Seu aplicativo precisa conseguir criar agentes separados: 24 na Arena, 48 na Pro.** Instalar a skill entrega as instruções, não os agentes. Se a coleta parar em 20, você recebe o que foi coletado, sem classificação e sem vencedora. [Por que um agente por proposta](#um-agente-por-proposta).

## Experimente

Depois de instalar, copie este pedido para uma conversa nova.

```text
Arena, como devo vender minhas peças impressas em 3D: por encomenda, em kits prontos ou por assinatura? Tenho uma impressora e duas horas livres por dia. Uma encomenda me toma 40 minutos de conversa e ajuste. Um kit, 10 minutos de embalagem.
```

Um trecho de resposta possível, escrito aqui só como exemplo:

> **Venceu o kit pronto.** Placar: 24 → 12 → 6 → 3.
>
> Em duas horas você embala 12 kits ou atende 3 encomendas. Pelo seu tempo, a encomenda só ganha se deixar mais que o lucro de 4 kits.
>
> Objeção que ficou de pé: essa conta ignora a fila da impressora. Cronometre a impressão de um kit antes de anunciar.

## Onde instalar

| Onde você usa a IA | Guia |
| --- | --- |
| ChatGPT, Gemini ou Claude, no celular ou no navegador | [Instalação pelo celular](#instalação-pelo-celular) |
| Codex, Claude Code ou Gemini CLI, no Windows, macOS ou Linux | [Instalação global e atualização](#instalação-global-e-atualização) |

## Instalação pelo celular

Funciona no iPhone e no Android, e também no navegador do computador. Abra esta página no Safari ou no Chrome e escolha o serviço que você usa. Cada conta tem sua própria instalação. Você não precisa de Terminal, Python nem de uma conta no GitHub.

### Qual arquivo baixar?

- **Gemini e ChatGPT:** [Baixar SKILL.md](https://github.com/linikerperes/arena-de-ideias/releases/latest/download/SKILL.md) com as instruções da Arena.
- **Claude:** [Abrir a versão mais recente](https://github.com/linikerperes/arena-de-ideias/releases/latest). Em **Assets**, toque no arquivo que começa com `arena-de-ideias-skill-` e termina em `.zip`. Mantenha o ZIP fechado. Ignore os arquivos **Source code**.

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

## Um agente por proposta

Cada competidor é uma **nova instância em contexto isolado**. Um agente não pode ocupar duas vagas, mesmo em lotes diferentes. O coordenador, o juiz e o auditor não contam. Modelos iguais podem chegar a ideias parecidas.

Com quatro vagas simultâneas **para competidores**, a Arena precisa de 7 lotes (4 + 2 de controle e mais 18 em cinco lotes); a Pro, de 12. O coordenador aguarda as entregas, registra o lote e libera as vagas antes de convocar novos agentes. Se o serviço permitir criar só quatro competidores no total, o placar fica em **4/24 ou 4/48, coleta parcial**. Não há simulação de vagas, classificação ou vencedora até completar a coleta.

### Uso do motor

Use Python 3.9+ e uma base SQLite privada nova. Execute no diretório da skill, com os textos em JSON pela entrada padrão. O motor organiza as etapas, mas não aciona agentes nem autentica as chamadas do aplicativo. O coordenador precisa conferir os eventos reais de criação e entrega.

- Em `python3 arena.py BASE init` (ou `init --pro`), envie `task`, `explorador` (ID da instância) e `caminhos` (lista de 6–12 strings distintas). Os campos opcionais são `weights` e `baseline`.
- Na coleta, `next --lote 3` limita a exibição e respeita a fronteira do controle. Envie os primeiros IDs pendentes com `submit --stage TOKEN`. Além de `mecanismo`, `diferencial`, `vence_se`, `origem`, `isolado: true`, `tese`, `premissa` e `teste`, o coordenador marca `via`: índice a partir de zero do caminho realmente usado, ou −1 para outro. O rótulo serve apenas para orientar os lotes.
- Em `mapa`, `steelman` e `remapa`, use códigos anônimos e os campos de `next`. Em `divergencia`, mantenha a vaga; se o autor não puder voltar, registre o novo revisor, `substituto: true` e `impedimento`. Substitutos não completam a contagem inicial de autores. Consulte o [protocolo completo](plugins/arena-de-ideias/skills/arena-de-ideias/SKILL.md).
- Para `defesa`, `delphi1`, `delphi2` e `diferenciar`, consulte `python3 arena.py BASE next --vaga C01` (substitua o ID). Sem a opção, o motor lista as pendências sem expor as fichas. Envie apenas a ficha do próprio autor; ele precisa continuar disponível para responder.
- Siga os campos de cada etapa, inclusive `guardiao`, `rechecagem`, `minoritaria`, `recurso` e `duelo`. A entrega só fica disponível após a auditoria. Use `python3 -X utf8 -B -m unittest discover` na raiz para testar os dois modos com dados fictícios.
- `status` mostra os indicadores e as etapas. `export` inclui informações privadas. Bases anteriores à 4.2 permitem apenas consulta e exportação; termine torneios anteriores com o motor correspondente.

### Recursos mantidos da versão 3.1.0

- **Resgate das eliminadas.** O juiz pode apontar até duas contribuições úteis por proposta. O motor envia à síntese as contribuições das propostas eliminadas, com o ID e a rodada de origem. A síntese explica o que aproveitou ou descartou.
- **Compreensão às cegas.** Uma pessoa ou um agente isolado tenta executar uma tarefa usando somente a entrega, sem dicas de quem a criou. Se faltar uma instrução essencial, a solução volta para correção e novo teste. Um resultado inconclusivo mantém a aprovação pendente. Uma simulação por agente não equivale a um teste com pessoas.

Para conferir a versão instalada, pergunte **“Arena de Ideias, qual é sua versão e a data da última atualização?”** No macOS ou Linux, confira o motor do Codex com `python3 ~/.agents/skills/arena-de-ideias/arena.py --version`.

## O que muda na 4.2

**As ideias competem separadamente até a escolha da campeã.** A Arena normal e a Pro usam as mesmas oito regras.

1. **DNA da proposta.** Registra mecanismo, premissa, diferencial e cenário de vitória. Mesmo se o autor mudar de estratégia, o original continua acessível.
2. **Crítica sem receita.** O autor recebe um problema e um teste, não a resposta do concorrente. Um revisor precisa confirmar que a crítica é neutra.
3. **Delphi isolado.** Uma revisão na normal, duas na Pro. Além do próprio trabalho, cada autor vê só a contagem de problemas por critério.
4. **Mapa atualizado.** A cada defesa e revisão Delphi, o motor compara os mesmos participantes antes e depois. Se estratégias se fundirem, os autores afetados recebem uma tentativa de diferenciação e o grupo passa por nova checagem.
5. **Repescagem por diversidade.** Uma família ausente pode recuperar uma vaga redundante se for viável, sem falha grave ou fatal, até um ponto abaixo do corte por mérito. A líder não sai. Metas de famílias: 12 em 48, 8 em 24, 6 em 12, 4 em 6 e 3 em 3. Sem cotas obrigatórias.
6. **Steelman minoritário.** Antes de eliminar a última opção de uma família, um revisor independente reconstrói seu melhor argumento, o suporte e o contexto de vitória. Uma subavaliação pode ir a outro juiz. Falhas fatais não são revertidas.
7. **Guardião da Diversidade.** Um agente separado verifica o DNA e aponta convergência, falsos diferenciais, consenso prematuro, abandono e risco de perder alternativas. Não atribui notas nem decide cortes.
8. **Campeã contra síntese.** Só depois da final se combinam contribuições. Outro juiz recebe os dois textos anônimos e embaralhados. A síntese precisa vencer; empate conserva a individual. Se houver referência anterior, ela enfrenta a selecionada. A opção escolhida passa pela auditoria e pela compreensão às cegas.

### Como começa

1. **Exploração.** Antes de receber propostas, um explorador que não concorre sugere de seis a doze caminhos específicos para a tarefa. Esses caminhos não são as famílias que o avaliador vai encontrar depois.
2. **Controle e memória entre lotes.** Os primeiros seis autores (doze na Pro) trabalham livremente, sem sugestões ou informação sobre outros trabalhos. Os seguintes recebem uma rota pouco explorada e apenas os nomes dos caminhos saturados. Não recebem textos, autores ou notas anteriores. As seis escolas continuam guiando essa exploração, inclusive missões que invertem premissas.
3. **Steelman antes de considerar algo repetido.** Um auditor agrupa os textos sem ver a autoria. Um segundo revisor deve apresentar, para cada integrante dos grupos com colisão, sua versão mais forte, o suporte disponível, quando venceria e o que o diferencia. Uma diferença causal pode justificar separar a família. Só depois se escolhe o representante. Isso não substitui o Steelman dos confrontos.
4. **Divergência sob demanda.** Os demais integrantes das famílias repetidas têm uma oportunidade de mudar o mecanismo após ver o diagnóstico, não antes. Uma revisão só entra se for viável, reduzir a concentração em pares e não perder mais de um ponto de força quando a original era viável. A original continua disponível para a síntese.

### Como ler o placar

- **DNA:** percentual dos participantes avaliados cujo mecanismo de origem foi preservado, segundo o Guardião.
- **Convergência:** pares de famílias antes diferentes que passaram a coincidir, divididos pelos pares antes diferentes no mesmo grupo. Sem pares comparáveis, o resultado é nulo, não 0%. São registrados o diagnóstico inicial, o resultado após a recuperação e a mudança acumulada desde o mapa aceito.
- **Final:** famílias entre as finalistas e ganho da síntese em pontos sobre a individual. Se uma opção for fatal, não há diferença numérica comparável.
- **Limite:** o motor verifica campos, identidades declaradas e consistência básica; o julgamento semântico e o isolamento efetivo dependem dos agentes e do coordenador.

A concentração é a fração de propostas na maior família. Até 25%: saudável; acima de 25% até 40%: atenção; acima de 40%: divergência obrigatória se a repetição se confirmar. Não é uma cota de eliminação. Caso não haja alternativa melhor, preserve a proposta e exponha a concentração residual.

A diversidade efetiva é o inverso de Simpson: **N² / soma dos quadrados dos tamanhos das famílias**. Com 12 propostas em cada uma de duas famílias, vale 2; com 23 em uma e 1 na outra, vale 1,09. O indicador depende do agrupamento editorial e não mede a qualidade da solução vencedora.

## Arquivos e limites

- [Instruções da skill](plugins/arena-de-ideias/skills/arena-de-ideias/SKILL.md)
- [Motor Python](plugins/arena-de-ideias/skills/arena-de-ideias/arena.py)
- [Instalador](instalar.py) e [testes](test_arena.py)

O motor local registra etapas em SQLite, calcula notas e organiza confrontos, repescagem e auditoria. O coordenador confere as instâncias no aplicativo. A regra de autoria vale também sem o motor Python. Os testes usam dados fictícios. Não publique bases que contenham informações da tarefa.

A instalação local não altera contas na nuvem. O uso pelo navegador ou celular requer a configuração da skill no respectivo serviço.

## Licença

[MIT](LICENSE). Você pode usar, alterar e redistribuir, inclusive em trabalho pago, mantendo o aviso de autoria.
