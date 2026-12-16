# Decodificação offline do ROFL da Elise

## Como retomar

O objetivo é extrair os eventos do replay salvo e compará-los com Match-V5. Manter os tempos em milissegundos, os valores desconhecidos como ausentes e as hipóteses separadas dos resultados verificados. A prioridade sugerida é identificar os efeitos e valores de dano pendentes, depois avançar em atributos, visão e generalização.

O protótipo usa `prototype/replay.html` e `prototype/replay-elise.js`. Os dados processados do mapa estão no commit de referência `2a386f2`. Não há um gerador único para todas as constantes do mapa. Para mudanças visuais, consultar AGENTS.md e a skill entre-filas-ui.

## Execução local

Testado com Python 3.11.15 e PyArrow 24.0.0. Usar o ambiente virtual do projeto com PyArrow instalado. Manter os asserts habilitados. Não é preciso conectar ao cliente ou à API.

1. Criar a pasta privada `prototype/rofl/dados` ou definir `ROFL_DIR` com o caminho absoluto de uma pasta privada existente.
2. Colocar nessa pasta uma cópia do replay como `partida.rofl`. Para usar o nome original, definir `ROFL_ARQUIVO` com o caminho completo do arquivo.
3. Para validar o combate, acrescentar as respostas Match-V5 da mesma partida em `match.json` e `timeline.json`. A visão precisa apenas da timeline e do índice. Esses arquivos contêm identificadores pessoais. Manter entradas e resultados locais, fora do Git.
4. Executar no PowerShell a partir da raiz do repositório. Os comandos substituem os intermediários e CSVs de mesmo nome na pasta de dados.

```powershell
$py = '.\.venv\Scripts\python.exe'
$src = '.\prototype\rofl'
if (!$env:ROFL_DIR) { $env:ROFL_DIR = (Resolve-Path "$src\dados").Path }
& $py "$src\indexar.py"
& $py "$src\ler_replay.py" --passo 100
& $py "$src\combate.py"
& $py "$src\validar_combate.py"
& $py "$src\canalizacoes.py"
& $py "$src\visao.py" | Set-Content -Encoding utf8 "$env:ROFL_DIR\visao-extraida.js"
```

Os leitores ler_replay.py e combate.py aceitam `--arquivo` para substituir a entrada e `--ao-vivo --inicio 55.5 --fim 57.5` para emitir NDJSON em tempo de reprodução. O modo cronometrado lê o arquivo salvo. A saída de visao.py contém apenas duas constantes JS. Não substituir o replay-elise.js inteiro por essa saída.

Referência de teste local — blocos.bin e indice.u32 idênticos byte a byte ao índice original. Os CSVs de movimento, ações e combate coincidiram com as exportações anteriores. As duas constantes de visão e as 160 canalizações foram verificadas contra o protótipo. Os relatórios históricos e o pacote privado não estão no Git.

## Formato e como investigar

ROFL 16.24.846.9498, 2.552.977 ms. Scripts especializados nesta partida. Preservar as verificações até ter mapeamento por versão, partida e campeão.

- indexar.py lê os blocos a partir do offset 29, cabeçalho little-endian <IIBIIB, Zstd quando comprimido. Os últimos quatro bytes dão o comprimento dos metadados JSON. O leitor encerra os blocos em len(b) - n - 260. O tipo 1 é a sequência jogável. Tipo 2 pode repetir estados. 3 e 4 são iniciais.
- Flags do cabeçalho de pacote — 0x80 tempo delta em ms, senão float32 em segundos. Segundo relógio float32. 0x10 tamanho de um byte, senão quatro. 0x40 reaproveita opcode. 0x20 net_id delta int8, senão uint32. Reiniciar estado em cada bloco. No índice há 2.176.379 registros em 131 blocos. blocos.bin contém payloads e cabeçalhos. indice.u32 tem nove inteiros little-endian por linha, 36 bytes. Na pasta de dados, exemplo que lê o primeiro impacto sem alterar os leitores filtrados:

```python
import struct
from pathlib import Path
raw = Path('blocos.bin').read_bytes()
for kind, block, ms, server_ms, flags, op, net, offset, size in struct.iter_unpack('<9I', Path('indice.u32').read_bytes()):
    if kind == 1 and op == 1268:
        print(ms, hex(net), raw[offset:offset+size].hex())
        break
```

Participantes 1 a 10 na ordem Ambessa, Elise, Ahri, Teemo, Karma, Mordekaiser, Quinn, Ezreal, Samira, Leona. Net ID de campeão = 0x40000150 + participantId nesta partida. Azul 1 a 5, vermelho 6 a 10. Nos CSV o tempo é em ms e o separador é ponto e vírgula com UTF-8 BOM. Em JS há índices de jogador começando em zero e IDs começando em um. Conferir o esquema antes de combinar.

## Mapa dos pacotes

| Opcode | Leitura e limites |
|---|---|
| 666 | ler_replay.py contém a tabela inv. Após translate, velocidade float32, contagem e máscara de deltas. Coordenadas multiplicadas por 2, deslocadas por 7358 e 7412. flag_extra indica um byte adicional de significado incerto. Uma nova rota substitui a anterior. |
| 197 / 603 | Morte e retorno, com estado anterior. Não confundir com recall. |
| 1131 ou 1266 seguido de 1283 | Início de ataque e alvo identificado por assinatura. Pode cancelar. Conferir impacto no 1268. |
| 901 | Ações, slots e itens. Código após a última sequência de quatro AA mais deslocamento de 20 bytes. Ver slots, forms, summoners em ler_replay.py. 1.438 outro_901. Elise E tem 77 eventos mapeados contra 168 na API. |
| 181 | canalizacoes.py usa início, fim 60 hexadecimal, duplicações no mesmo tick, retorno à base no 666 e primeira rota após TP. 99 recalls concluídos, 52 cancelados e 9 TPs. O CSV de ações identifica só cinco TPs por D/F. Ambessa e Mordekaiser têm outros quatro. |
| 290 e 1137 | Fim de acampamentos. Há 120 registros eliseClears no JS. O gerador original de clears não foi preservado. Reconstruir e confrontar com o snapshot antes de alterar. 1137 também ocorre em outros objetos. |
| 693 | combate.py contém rep, records e update. Substituição e reordenação de pares e ímpares, grupos e máscara de bits. Grupo 5 dos campeões, bits 0/1 vida, 15/16 recurso, 3 escudo comum, 5 provável escudo mágico de Leona. Bits 7/8 sem semântica confirmada. FF zero, FE escape, bit 10 especial. Não inferir absorção de toda queda de escudo. |
| 1268 | Net ID do cabeçalho é o alvo. x[4:6] identifica a origem para os 10 campeões. x[0] >> 3 dá 19 físico, 20 mágico ou 22 verdadeiro. damage_table transforma os quatro bytes finais de algumas variantes em float32 big-endian. Valores 1/2 em formatos curtos são inferências. Os nomes de efeitos são hipóteses por assinatura, cast e resumo de morte. Não usar uma tabela de outro opcode. |
| 1248 / 666 / 1137 | visao.py cruza criação, primeira coordenada estacionária e desaparecimento com WARD_PLACED e WARD_KILL. 197 sentinelas e 105 cogumelos, 68 destruições na API. Duas coordenadas estimadas em 1872077 e 1933554 ms pelos objetos coincidentes na destruição. |
| 494 / 1160 | Entrar e sair da visão, inferidos pelo padrão. c055 = observador azul, c03a = vermelho. 1.459 janelas de campeões. Em 767/769 ataques o alvo estava visível, nos outros dois saiu 33 ms antes. A névoa desenhada é aproximada e independente desses intervalos. |

## Onde retomar

1. Começar por dano.csv. De 25.484 impactos, 47 não têm valor, 24 deles entre campeões. Não imputar zero. Agrupar por comprimento, flags e sufixo. Combinações frequentes (bytes, último byte hex) são (14,b9) 13 casos, (13,ce) 8, (13,69) 8, (14,ce) 6 e (13,57) 6. Comparar mesmo alvo, tick e 693 próximo, respeitando regeneração, múltiplos efeitos e atraso. Rever amount() antes de expandir.
2. Dos 22.095 impactos de jogadores, 17.532 têm valor e rótulo, 4.519 têm valor sem rótulo, 44 sem valor. Nos 4.519 há 3.180 com assinatura 3fa38ea7 em todos os campeões e três tipos de dano. Não mapear a uma habilidade única. Outros 779 não têm assinatura, 745 deles do Teemo. Investigar primeiro esse conjunto e os códigos 22473e62 (263) e 65e3d79c (223). Este último também aparece no Smite. Separar por atacante, alvo, tamanho, bytes auxiliares, intervalo após 901 e recorrência de ticks. Cruzar com victimDamageReceived e victimDamageDealt da timeline, itens, runas e casts. Manter bruto e nível de confiança.
3. Conferir campos 7/8, escudo especial, efeitos absorvidos, itens e recursos por campeão. Mapear origens de tropas, estruturas, invocações e monstros. Verificar onde aplicar filtros de alvos antes de comparar dano total.
4. Visão — investigar tropas, arbustos, sentinelas desativadas, revelação e furtividade. Verificar em outra partida antes de generalizar as assinaturas. Validar ordem de jogadores, net IDs, tabelas e layouts de cada patch. Não remover as travas de versão para forçar uma leitura.
5. Automatizar a exportação das constantes ainda manuais e adicionar testes com outra partida. Manter o replay offline e a alternativa de Kha'Zix intactos.

## Testes de regressão e integração

- 62.152 rotas e 255.290 amostras a cada 100 ms. Mediana de 6 unidades na comparação amostrada com a API, 394/440 abaixo de 30. 5.024 inícios de ataque. 50 Flashes e 34 usos de Smite. Um Smite pode gerar vários impactos.
- 53.791 atualizações de atributos. Em 440 comparações, diferenças menores que 1 em 420 de vida, 439 de vida máxima, 407 de recurso e 440 de recurso máximo. validar_combate.py compara 60 totais por tipo e jogador com diferença abaixo de 1. Dano causado a campeões e recebido de todas as fontes. Isso não certifica a atribuição de cada habilidade ou totais contra outros alvos.
- Primeiro acampamento da Elise — ataque 55.259 s, impacto 55.794 por 42,61. Q humana 55.627, impacto 56.061 por 87,61. Monstro causa 37,5 em 56.395, vida 630 para 592,5 em 56.462. Em 56.529 há dois efeitos separados de 48,47 e 11,89.
- replay-elise.js traz eliseTracks (segundos, coordenadas, estado 1 morte e 2 salto, amostras de 2 s com âncoras), eliseClears (segundos, jogador e acampamento base zero), eliseChannels (início/fim/duração e destino no TP), eliseSpells (segundos, índice base zero, dano do Smite ou origem e destino do Flash), eliseVitals (segundos, porcentagens com visibilidade contextual), eliseHits (ms, IDs base um, dano ou null), eliseSight e eliseWards. O HTML agrupa 5.630 impactos entre campeões em 157 confrontos, com limites de 4,5 s e 2.600 unidades para envolvidos comuns ou 2 s e 1.200 unidades sem participante comum. Há 112 lutas no filtro principal e duas 5 × 5. São heurísticas.
- Conferir replay.html#t=211 para recall, #t=223 para TP, #t=170 para sentinela da Karma destruída pela Quinn em 171.138 s, #t=274.4 para Flash. Verificar lutas às 33:21 e 38:20 e a partida alternativa para Kha'Zix. Os painéis e gráfico são de espectador, mesmo com visão de equipe.

## Prompt para o próximo chat

Leia prototype/rofl/HANDOFF.md. Continue o decoding offline da partida da Elise a partir dos dados privados locais. Comece reproduzindo os testes e investigando os 47 impactos sem valor e as assinaturas sem efeito identificado. Preserve os dados brutos e as hipóteses separadas das confirmações. Valide os totais, mostre exemplos com timestamps e registre o que ainda falta. Antes de mexer no protótipo ou alterar mais de 20 linhas, proponha o plano seguindo AGENTS.md. Não publique o pacote privado.
