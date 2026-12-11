# Arena de Ideias 1.1.1

## O que é a Arena de Ideias?

A Arena é uma skill que faz o ChatGPT **comparar opções antes de recomendar uma**. Pense num mini debate: uma perspectiva propõe uma saída, outra procura falhas e outra tenta simplificar. O mesmo modelo simula esses pontos de vista; não são várias IAs conversando entre si.

**Requisito obrigatório é eliminatório.** Se o seu orçamento é de R$ 1.500, uma opção de R$ 2.000 fica de fora, mesmo que seja melhor nos outros critérios. Se nenhuma opção passar, a Arena diz que não há vencedora, corrige a falha e confere de novo antes de recomendar uma.

## Instalar no ChatGPT pelo celular ou computador

Não precisa de Codex, Terminal nem de um projeto compartilhado.

1. Toque em **[Baixar SKILL.md](https://github.com/linikerperes/arena-de-ideias/releases/download/v1.1.1/SKILL.md)**. Se o celular mostrar uma prévia, use a opção de baixar ou salvar em **Arquivos/Downloads**.
2. Abra o **[ChatGPT](https://chatgpt.com/)** e entre na sua conta. Se não encontrar o menu no aplicativo, tente abrir o ChatGPT no navegador.
3. Se aparecer **Plugins → Skills → Adicionar → Criar com chat**, abra essa opção. Anexe o **SKILL.md** com o botão **+** e envie:

   > Crie e instale uma skill pessoal chamada Arena de Ideias usando o SKILL.md anexo, sem resumir ou reescrever as instruções.

4. Se o ChatGPT mostrar **Instalar**, confirme. Abra um novo chat e teste: “Use a Arena de Ideias para comparar duas opções.”

**Não apareceu a aba Skills?** A instalação depende da conta e das permissões do workspace. Para usar sem instalação, abra um chat comum, anexe o mesmo arquivo e escreva: “Use as instruções do SKILL.md anexo para conduzir a Arena neste chat.” Isso vale apenas para aquele chat. [Ajuda oficial sobre Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

## Instalar no Codex pelo terminal (macOS e Windows)

Esta opção é para usar a Arena no **Codex do computador**. Antes, tenha o [Codex CLI](https://github.com/openai/codex#readme) e o Git instalados. Para conferir se o Codex está instalado, digite `codex --version`.

1. **macOS:** aperte **⌘ + Espaço**, digite **Terminal** e pressione **Enter**. **Windows:** abra **Iniciar**, digite **PowerShell** e pressione **Enter**.
2. Rode os comandos abaixo, um de cada vez. Só rode o segundo se o primeiro terminar sem erro:

```sh
codex plugin marketplace add linikerperes/arena-de-ideias
codex plugin add arena-de-ideias@arena-de-ideias-local
```

3. Digite `codex` para abrir uma sessão nova e peça: “Use a Arena de Ideias para comparar duas opções.”

**E no celular?** A instalação pelo terminal não aparece automaticamente no ChatGPT do celular, nem usando a mesma conta. Para usar a Arena em um chat comum no celular, siga o [passo a passo acima](#instalar-no-chatgpt-pelo-celular-ou-computador).

## Arquivos

- [SKILL.md](plugins/arena-de-ideias/skills/arena-de-ideias/SKILL.md): instruções da versão 1.1.1.
- [ZIP da skill](https://github.com/linikerperes/arena-de-ideias/releases/download/v1.1.1/arena-de-ideias-skill-1.1.1.zip): pasta com somente o SKILL.md, sem catálogo ou scripts.
- O repositório também mantém o catálogo local para uso opcional no Codex; não é necessário no ChatGPT.
