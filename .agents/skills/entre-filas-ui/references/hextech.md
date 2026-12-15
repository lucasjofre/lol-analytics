# Hextech no Entre filas

Use as observações da primeira seção para entender a hierarquia do cliente. As demais seções traduzem essa leitura para o projeto. A Riot descreve implementações e exemplos históricos. Os artigos não definem uma escala obrigatória de cores, fontes, medidas ou durações.

## O que observar nas imagens da Riot

No [artigo sobre a interface Hextech](https://www.riotgames.com/en/news/under-hood-league-client%E2%80%99s-hextech-ui), a Riot explica como telas independentes compartilham componentes, estilos tipográficos, paleta e curvas de animação. Os diagramas de dependências e sincronização explicam arquitetura. Para decisões visuais, consulte estas figuras.

- [Seleção de campeão](https://www.riotgames.com/darkroom/1440/3ff6f7a4fa30c2dd2ffed64e9e96fa99:915075d2be01f38e78f494f68f733541/lcuuiheader.png). A arte ocupa o centro. Arcos enquadram o foco, fileiras laterais alinham retratos circulares e uma faixa inferior reúne miniaturas retangulares. A perspectiva e as camadas externas ilustram o artigo.
- [Confirmação de partida](https://www.riotgames.com/darkroom/original/c7982215a885d166084d77b198655454:fa505c2b6f6201bb0eda5c34c50a199c/lcu-ui-ready-check.gif). Sobre a tela escurecida, aros dourados finos delimitam o espaço do temporizador ciano. Símbolo, título marfim e contexto menor formam um eixo. A ação principal se encaixa no aro. A secundária fica abaixo. Após o aceite, o símbolo se ilumina, o texto informa a espera, o botão perde contraste e a recusa desaparece.
- [Configurações de som](https://www.riotgames.com/darkroom/original/50f699187ca8a17f24be5edfbcffa9d3:b036493b73fe007e36102c26866c409f/lcu-ui-typography-styles.png). Observe o painel à esquerda, com navegação lateral, traço vertical na opção ativa, caixas quadradas, trilhos finos e cursores em losango. As setas e cores do diagrama explicam o áudio. Apesar do nome do arquivo, a imagem não fornece medidas tipográficas.
- [Comparação de movimento](https://www.riotgames.com/darkroom/original/4863befbbd0a8ed82af0d1696937c5d7:2f88ba0bae19e00f6786d1f50e447a6d/lcu-ui-animation-comparison.gif). Compare a chegada do mesmo emblema em três colunas. A desaceleração suave (ease-out), o amortecimento (cushioned) e o encaixe brusco (magnetic) dão pesos diferentes à mesma mensagem.

O [artigo sobre animação do cliente](https://www.riotgames.com/en/news/animation-league-legends-client) mostra o [botão Jogar](https://www.riotgames.com/darkroom/original/5481cfff6cbe2c7f1d7d321b0dc40363:fc700270634e7b949cf98b868a4383d6/animationtech-3.gif). O contorno ciano termina em ponta, o emblema atravessa a borda esquerda e o estado indisponível usa uma moldura cinza simples. O navegador desenha o texto separadamente para permitir tradução.

## Composição e acabamento

- Escolha o foco pela tarefa. Na visão geral, destaque a métrica ou partida em análise. No replay, dê ao mapa a maior área contínua. Alinhe os detalhes ao lado e a linha do tempo abaixo. Em largura reduzida, mantenha mapa e controles juntos antes dos detalhes.
- Mantenha a base plana e escura, com separações por espaço, alinhamento e filetes discretos. Concentre profundidade no elemento em foco. Essa economia de relevo acompanha a [descrição visual do cliente pela Riot](https://www.riotgames.com/en/news/complementary-visual-design-in-spirit-blossom).
- Use metal dourado para delimitar a estrutura e luz turquesa para mostrar atividade. Se houver brilho, concentre-o na borda ativa. Evite halos em texto e uma moldura ornamental por estatística.
- Prefira retas e cantos discretos nos painéis. Reserve chanfros, entalhes simétricos e losangos para encaixes, cursores ou uma ação de destaque. Use círculos para retratos, progresso radial e emblemas. Preserve a silhueta de itens e feitiços em miniaturas quadradas.
- Se usar arte de fundo, mantenha a área de leitura escura e estável. Preserve o rosto ao recortar retratos. Remova detalhes que virem ruído no tamanho final.

## Hierarquia e componentes

A paleta e as famílias da skill são convenções locais. Consulte o CSS embutido da tela antes de escolher valores. Em `prototype/index.html`, a navegação ativa usa `--gold` no ícone e no sublinhado. Em `prototype/replay.html`, a seleção usa `--gold` e as equipes usam `--blue` e `--red`. Preserve esses significados ao editar um controle isolado.

| Elemento | Aplicação no projeto |
| --- | --- |
| Título e contexto | Use serifada em destaque e contexto menor sem serifa. Reserve maiúsculas levemente espaçadas para chamadas curtas. Confira acentos, nomes longos e números com as fontes substitutas. |
| Navegação e abas | Mantenha o item atual distinguível após retirar o ponteiro. Combine texto claro com filete na borda do eixo de navegação. Preserve `aria-current` para a página atual. |
| Ação principal | Use fundo escuro, texto marfim e contorno turquesa. Se houver recortes ou brilho, separe-os do rótulo em HTML para acomodar o português. |
| Ação secundária | Use moldura retangular fina e discreta. Reserve o maior contraste para a decisão principal. |
| Filtros e menus | Alinhe rótulo, valor e indicador de abertura. Na lista aberta, marque a escolha com símbolo ou filete persistente, distinto do realce sob o ponteiro. |
| Controle deslizante | Diferencie percurso, trecho preenchido e cursor. Mostre o valor ou tempo exato junto ao controle. Preserve uma área de interação maior que o traço visível. |
| Tooltip e diálogo | Use fundo opaco e borda fina para detalhes locais. Em decisões bloqueantes, escureça o entorno, explicite a consequência e agrupe as ações. Reserve o aro de contagem para um prazo real. |

Para ações principais, reutilize `.cta` em `prototype/hextech.css`. O brilho percorre a moldura no hover e no foco. A ponta se retrai durante a pressão. Preserve o texto em HTML e use ícones locais do [cliente](https://raw.communitydragon.org/latest/plugins/rcp-fe-lol-static-assets/global/default/) no tamanho de uso. Mantenha controles auxiliares discretos.

## Estados e movimento

- **Repouso e hover** — realce texto ou borda sem deslocar o conteúdo. Evite que o hover pareça uma escolha já aplicada.
- **Foco e pressão** — use contorno externo visível ao teclado, inclusive no item selecionado. Durante a pressão, reduza a luminosidade interna até soltar.
- **Seleção e indisponibilidade** — mantenha um indicador de seleção além da cor. Em botões de alternância, sincronize-o com `aria-pressed`. Ao desabilitar, retire o brilho e a resposta ao ponteiro, mantendo o rótulo legível.
- **Confirmação e espera** — mude o texto e o símbolo assim que a ação for aceita. Se ainda houver processamento, diferencie a entrada breve do estado contínuo de espera. Encerre o efeito ao concluir.
- **Ritmo** — use desaceleração suave em filtros e painéis, chegada amortecida em confirmações e encaixe brusco apenas para urgência. Reutilize os tempos da tela. Os fades de 200 e 300 ms do artigo pertencem ao vídeo de confirmação.
- **Implementação** — prefira transições CSS de opacidade e transformação para efeitos simples. Com movimento reduzido, preserve o estado final e o progresso funcional sem pulsação ou zoom decorativo.

## Estatísticas e replay

- Alinhe valores comparáveis à direita, mantenha unidades junto dos valores e reduza o contraste das linhas de grade. Destaque a série ou linha escolhida com traço, marcador ou rótulo. Não use dourado isolado para indicar seleção onde já representa ouro da partida.
- No mapa, mantenha o símbolo da equipe visível dentro do anel de seleção. Use um contorno neutro para separar o marcador do terreno. Restrinja o turquesa dos controles à área de comando quando puder ser confundido com o lado azul.
- Na linha do tempo, diferencie cursor atual, eventos e intervalo selecionado pela forma. Ao pausar ou avançar, mantenha tempo, botão e mapa sincronizados. Evite efeitos contínuos que sugiram reprodução durante a pausa.
- Ao revisar, compare a tela em tamanho real e em largura estreita. Experimente teclado, ponteiro e estados persistentes. No replay, confira marcadores sobre terreno claro e escuro, eventos próximos e recursos visuais sem rede.
