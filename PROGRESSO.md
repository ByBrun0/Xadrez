# Progresso do projeto

## Estado das fases

- [x] Fase 1. Câmera, escala da mesa e qualidade. A [auditoria original](FASE_1.md) documenta a fase. A subfase 2A substitui as alturas históricas das árvores. O jogo renderizou na Intel UHD e passou nos testes de câmera livre, colisão, restauração e três perfis.
- [x] Subfase 2A. Galeria com 21 modelos, três vistas por modelo, integração das árvores e correção do vento. A meta de desempenho está discriminada abaixo.
- [x] Subfase 2B. Céu e astros, com 21 modelos e 63 vistas registradas na galeria de desenvolvimento.
- [x] Subfase 2C. Biblioteca de 41 estruturas e monumentos, com três vistas por modelo.
- [x] Subfase 2D. Fauna com 20 modelos e conjuntos animados e 60 vistas na galeria.
- [x] Subfase 2E. Água e efeitos visuais com 27 modelos e 81 vistas.
- [x] Fase 3 — integração visual da Praça. A meta de desempenho continua em aberto.
- [x] Fase 3 — integração visual da Floresta · Jungle. A meta de desempenho continua em aberto.
- [x] Fase 3 — integração visual do Faroeste e do Deserto. Medições e evidências abaixo.
- [x] Fase 4 — integração visual dos mapas 5 a 8. A medição de desempenho está discriminada abaixo.
- [ ] Fases 5 e 6 aguardam solicitação.

## Fase 4 — Mapas 5 a 8

- [x] **Templo das Marés.** O oceano se prolonga além do recife e permite ver algas, corais e colunas sob a superfície. Peixes-palhaço, peixes-cirurgião, baleia, golfinhos, arraias, tartarugas, águas-vivas e gaivotas usam os modelos articulados da galeria. A onda usa o perfil da finalização e cresce e recua a cada 28 segundos. Os feixes giram junto às lentes dos dois faróis e permanecem ativos sob chuva. [Recife](validacao/mares_fase4/recife.jpg) · [Baleia](validacao/mares_fase4/baleia.jpg) · [Onda](validacao/mares_fase4/onda.jpg) · [Farol na chuva](validacao/mares_fase4/detalhe.jpg) · [Órbita 1](validacao/mares_fase4/orbita-1.jpg) · [Órbita 2](validacao/mares_fase4/orbita-2.jpg)
- [x] **Salão das Lanternas Suspensas.** O bairro ao redor da mesa deu lugar ao mar. Seis embarcações de três tipos balançam junto aos arcos e às pontes. As lanternas sobem de emissores junto aos barcos. Fitas se movem nos arcos e a bioluminescência aparece na água. A cidade iluminada ocupa a margem distante. [Barcos](validacao/lanternas_fase4/barcos.jpg) · [Pontes e lanternas](validacao/lanternas_fase4/detalhe.jpg) · [Cidade](validacao/lanternas_fase4/cidade.jpg) · [Órbita 1](validacao/lanternas_fase4/orbita-1.jpg) · [Órbita 2](validacao/lanternas_fase4/orbita-2.jpg)
- [x] **Jardim dos Ventos.** A distribuição reserva espaço para as ilhas fixas e usa a diagonal das ilhas geradas para calcular a distância mínima. Andorinhas acompanham o circuito aéreo. As quedas passam sob as ilhas e terminam em névoa, entre camadas de nuvens. O horizonte inclui balões, aeroplano, arco-íris e uma ilha com castelo. [Castelo](validacao/ventos_fase4/detalhe.jpg) · [Queda](validacao/ventos_fase4/queda.jpg) · [Arco-íris](validacao/ventos_fase4/arco.jpg) · [Órbita 1](validacao/ventos_fase4/orbita-1.jpg) · [Órbita 2](validacao/ventos_fase4/orbita-2.jpg)
- [x] **Observatório das Órbitas.** O fundo combina uma faixa estelar com uma galáxia espiral, nebulosa e astros em profundidades diferentes. O sistema inclui gigante gasoso, planeta rochoso, planeta com anéis, asteroides, cometa, meteoro, estrela cadente e estação em órbita lenta. [Galáxia](validacao/orbitas_fase4/detalhe.jpg) · [Estação](validacao/orbitas_fase4/estacao.jpg) · [Anéis](validacao/orbitas_fase4/aneis.jpg) · [Órbita 1](validacao/orbitas_fase4/orbita-1.jpg) · [Órbita 2](validacao/orbitas_fase4/orbita-2.jpg)

As Aulas 14–20 fundamentam as transformações de câmera e modelo, a Aula 25 fundamenta as partículas e a Aula 27 fundamenta as ondas. Os animais compartilham malhas animadas na GPU. Os feixes, a névoa e os astros usam amostras ao longo da direção de visão. O perfil baixo reduz o número de aves, partículas, subdivisões e amostras volumétricas. [Integração](graficos/fase_quatro.py) · [Água](graficos/agua.py) · [Onda compartilhada](graficos/efeitos_cinema.py)

Para explorar, execute `python main.py` e aplique o mapa na galeria. O verificador `python -B -m verificadores.verificar_fase4` captura oito direções, vistas de detalhe e damas. O FPS publicado é a mediana de três séries de 100 quadros por perfil em 1100 × 800, sem sincronização vertical. [Marés](validacao/mares_fase4/desempenho.json) · [Lanternas](validacao/lanternas_fase4/desempenho.json) · [Ventos](validacao/ventos_fase4/desempenho.json) · [Órbitas](validacao/orbitas_fase4/desempenho.json)


## Fase 3 — Faroeste

- [x] O saloon, o telégrafo, a estação e o armazém têm varandas, letreiros e alturas de 4 a 4,53 m, frente à mesa de 0,80 m. Duas ruas transversais organizam as fachadas do fundo. Os paredões estratificados abrem passagem para a ferrovia. [Rua principal](validacao/faroeste_fase3/rua.jpg) · [Cidade e cânion](validacao/faroeste_fase3/cidade.jpg)
- [x] A via antiga estava centrada em X = 0 e o trem seguia X = −20. Rodas e trilhos agora usam a mesma bitola e o mesmo eixo. A montagem verifica os limites transformados de cada estrutura ao longo de toda a via. A menor folga entre o corredor do trem e uma estrutura foi de 1,40 m. [Locomotiva e vagões](validacao/faroeste_fase3/trem.jpg) · [Medição](validacao/faroeste_fase3/desempenho.json)
- [x] A planta seca é formada por ramos curvos entrelaçados e rola com um rastro de poeira. Cavalos, barris, cercas, cataventos móveis e lampiões ocupam a rua e o curral. [Tumbleweed](validacao/faroeste_fase3/tumbleweed.jpg) · [Curral](validacao/faroeste_fase3/curral.jpg)
- [x] Revisão em oito direções e troca para damas. [0–135°](validacao/faroeste_fase3/orbita-1.jpg) · [180–315°](validacao/faroeste_fase3/orbita-2.jpg) · [Damas](validacao/faroeste_fase3/damas.jpg)

## Fase 3 — Deserto

- [x] O oásis tem uma lâmina de água animada, margem com vegetação, poço e palmeiras. O piso, as ruínas e as dunas próximas compartilham as mesmas posições e alturas nos três perfis. As dunas ocupam áreas separadas da água. Na órbita centrada na mesa, palmeiras e ruínas que interceptam a linha de visão dão lugar ao tabuleiro. A comparação usa a mesma câmera e o mesmo instante, em baixa, normal e alta, da esquerda para a direita. [Oásis](validacao/deserto_fase3/oasis.jpg) · [Comparação dos perfis](validacao/deserto_fase3/perfis.jpg)
- [x] Quatro pirâmides escalonadas desenham o horizonte. A maior tem 12 m de altura e 16 m de base. Junto à mesa há duas colunatas de 2,67 m, tochas e um obelisco com inscrições. [Pirâmides](validacao/deserto_fase3/piramides.jpg) · [Colunata e tocha](validacao/deserto_fase3/ruinas.jpg) · [Hieróglifos e cactos](validacao/deserto_fase3/inscricoes.jpg)
- [x] O vulto anterior vinha de `Horizontes.preparar_moveis`. Eram cinco corpos feitos de esferas com pernas de caixa, deslocados em bloco. Agora cinco camelos da galeria levam alforjes e percorrem duas retas ligadas por curvas, com espaçamento constante ao longo do trajeto. [Caravana](validacao/deserto_fase3/caravana.jpg)
- [x] As cristas de areia aparecem em várias distâncias. A miragem apresenta silhuetas invertidas e oscila perto do chão. **B** ou o botão de areia no painel alterna a tempestade. As faixas de poeira passam fora da área de jogo. [Miragem](validacao/deserto_fase3/miragem.jpg) · [Tempestade](validacao/deserto_fase3/tempestade.jpg)
- [x] Revisão em oito direções e troca para damas. [0–135°](validacao/deserto_fase3/orbita-1.jpg) · [180–315°](validacao/deserto_fase3/orbita-2.jpg) · [Damas](validacao/deserto_fase3/damas.jpg)

**Técnicas e reprodução.** As transformações das Aulas 14–20 posicionam fachadas, veículos e cargas. Os modelos de revolução das Aulas 22–23 formam rodas, barris e suportes. A Aula 25 fundamenta as partículas de poeira e areia, e a Aula 27, a água ondulada. As extensões incluem lotes de instâncias, descarte das estruturas fora do campo visual, animação da fauna na GPU e amostragem de volumes para fogo e fumaça. [Integração](graficos/mapas_aridos.py) · [Estruturas](graficos/estruturas.py) · [Efeitos](graficos/efeitos_ambientais/render.py)

Execute `python main.py` e selecione o mapa na galeria. Para recriar as capturas e medir três séries de 100 quadros por perfil na sua máquina, execute `python -B -m verificadores.verificar_aridos`. O perfil baixo reduz partículas, subdivisões da água e amostras de fogo e fumaça. Baixa, normal e alta usam, respectivamente, 46, 62 e 92 m de alcance, além dos ajustes de sombra e pós-processamento do jogo. [FPS do Faroeste](validacao/faroeste_fase3/desempenho.json) · [FPS do Deserto](validacao/deserto_fase3/desempenho.json)

O renderizador reutiliza a seleção de estruturas e plantas enquanto a câmera permanece na mesma vista. Quando toda a caravana sai de quadro, suspende o envio de camelos, alforjes e sombras à GPU. Na vista restaurada de xadrez em 1100 × 800 na Intel UHD Graphics, as medianas foram 140,9 / 140,7 / 131,2 FPS no Faroeste e 122,6 / 113,1 / 106,4 FPS no Deserto (baixa / normal / alta). No perfil normal, o Deserto ficou 6,9 FPS abaixo da referência de 120.

## Fase 3 — Floresta · Jungle

- [x] As 52 árvores medem de 2,83 a 3,19 m para uma mesa de 0,80 m. Dez troncos compõem a clareira. A constante `TREE_SCALE["floresta"]` controla o limite de 3,20 m. Na órbita centrada na mesa, a cena oculta as árvores que encobririam o tabuleiro. A câmera livre permite inspecioná-las. [Órbita de 0° a 135°](validacao/floresta_fase3/orbita-1.jpg) · [Órbita de 180° a 315°](validacao/floresta_fase3/orbita-2.jpg)
- [x] O rio faz curvas, tem de 1,92 a 2,45 m de largura e se estende além do alcance da câmera nos dois sentidos. A corrente tem ondulações, espuma junto às margens e névoa nas curvas. [Rio e margens rochosas](validacao/floresta_fase3/rio.jpg)
- [x] Três macacos animados ocupam galhos com cipós. Samambaias, arbustos, flores, cogumelos e folhas caídas compõem o chão. [Macaco no galho](validacao/floresta_fase3/macaco.jpg) · [Sub-bosque](validacao/floresta_fase3/sub-bosque.jpg)
- [x] Os vaga-lumes piscam em três grupos. Feixes de luz atravessam a clareira em tempo seco. A chuva intensifica o vento e reduz o alcance visual. [Vaga-lumes](validacao/floresta_fase3/vaga-lumes.jpg) · [Feixes de luz](validacao/floresta_fase3/luz.jpg) · [Tabuleiro sob chuva](validacao/floresta_fase3/chuva.jpg)
- [x] O verificador percorre oito ângulos em xadrez, vira o tabuleiro para damas e retorna ao xadrez para medir os perfis. [Vista de damas](validacao/floresta_fase3/damas.jpg)

As transformações e os shaders das Aulas 15–20 posicionam os animais nos galhos. A modelagem paramétrica e as deformações das Aulas 22–24 dão forma às árvores e animam as folhas. As ondas da Aula 27 movimentam o rio. Como extensões, a GPU desenha várias plantas com a mesma malha, descarta grupos fora da vista e amostra o interior dos volumes para compor névoa e raios. [Integração da floresta](graficos/floresta.py) · [Árvores e visibilidade](graficos/bosque.py) · [Água e volumes](graficos/efeitos_ambientais/efeito.frag)

O perfil baixo desenha dez vaga-lumes por grupo e usa 22 amostras por volume. Normal e alto usam vinte insetos e 46 amostras. A distância de renderização passa de 46 para 62 e 92 m. Os perfis também ajustam sombras, atmosfera e pós-processamento. Para testar no jogo, execute `python main.py`, aplique **Floresta · Jungle** na galeria, gire a câmera e alterne a chuva. Para reproduzir as capturas e medir sua máquina, execute `python -B -m verificadores.verificar_floresta`.

## Fase 3 — Praça

- [x] Árvores de 1,94 a 2,20 m em torno da mesa de 0,80 m. A altura de referência é configurável em `TREE_SCALE["dia"]`. Oito vistas a intervalos de 45° mostram a distribuição das árvores, as fachadas e as linhas de visão do tabuleiro. [Primeira meia-volta](validacao/praca_fase3/orbita-1.jpg) · [Segunda meia-volta](validacao/praca_fase3/orbita-2.jpg)
- [x] Os pombos circulam o pátio e os pedestres caminham nos passeios externos. As fontes usam o jato baixo da biblioteca de efeitos durante a partida. [Pombos e pedestres](validacao/praca_fase3/dia.jpg) · [Passeio](validacao/praca_fase3/passeio.jpg) · [Fonte](validacao/praca_fase3/fonte.jpg)
- [x] O ciclo completo dura quatro minutos. O céu acompanha a direção da câmera, as nuvens se deslocam e os postes acendem gradualmente ao entardecer. [Céu diurno](validacao/praca_fase3/nuvens.jpg) · [Entardecer](validacao/praca_fase3/entardecer.jpg) · [Noite](validacao/praca_fase3/noite.jpg) · [Lua e estrelas](validacao/praca_fase3/luar.jpg) · [Chuva](validacao/praca_fase3/chuva.jpg)

Para reproduzir as capturas e a medição, execute `python -B -m verificadores.verificar_praca` na raiz do projeto. Para explorar a cena, abra `python main.py` e selecione Praça na galeria.

## Como testar

Execute `python -m galerias.galeria_vegetacao` na raiz. As setas trocam de modelo, **S** troca a seed, **Espaço** pausa e retoma e **V** alterna entre calmaria, vento normal e vento forte. Arraste para girar e use a roda para aproximar. É possível ver a face inferior. O título identifica o modelo, a seed e o número de triângulos.

Execute `python main.py` para jogar. Selecione Praça, Floresta, Deserto ou Jardim dos Ventos na galeria de mapas, aplique o mapa e alterne Chuva. Execute `python -B -m verificadores.verificar_vegetacao` para recriar as pranchas e medir os oito mapas. As opções `--galeria` e `--mapas` repetem apenas uma parte. `python -B -m testes.test_vegetacao` verifica altura e inserção dos pecíolos.

## Causa do defeito nas folhas

O vertex shader anterior calculava a dobra por altura absoluta no mundo (`h = max(mundo.y - 3.5, 0)`). A cena aplicava o vento às copas já agrupadas e desenhava o tronco em outra passagem, imóvel. Assim, vértices no encontro com os galhos recebiam deslocamentos diferentes. A altura exagerada da Floresta ampliava o desencaixe. Não havia pivô por folha. Na Praça e na Floresta as copas eram elipsoides opacos. Ordenação de transparências não explica esse movimento.

Em [vegetacao.py](graficos/vegetacao.py), cada lâmina guarda a inserção do pecíolo junto de seus vértices. Em [renderizador.py](graficos/renderizador.py), a rotação de tremor ocorre em torno desse ponto. Uma segunda transformação curva tronco, galhos e folhas juntos antes da matriz de instância. A base permanece presa ao solo em qualquer altitude de ilha. O shader corrige as normais, ilumina as duas faces e aproxima a transmissão da luz através da folha. As folhas usam profundidade opaca. O teste compara a posição do primeiro anel de cada lâmina com o pivô, nas seis espécies e nos dois níveis de detalhe.

## Escala e integração

A altura da mesa é 0,80 m. `TREE_SCALE` em [escala_mundo.py](graficos/escala_mundo.py) expressa em metros a altura máxima de cada espécie no mapa. A altura individual varia entre 88% e 100% dessa referência. A conversão para o sistema legado ocorre ao instanciar a árvore. Todos os perfis compartilham as posições e sementes. Floresta e Jungle correspondem ao mesmo mapa.

| Mapa | Altura máxima | Mesa × | Órbita de 360° | Chuva e vento em câmera fixa |
|---|---:|---:|---|---|
| Praça | 2.20 m | 2.75 | [0–135°](validacao/vegetacao/mapa-dia-1.jpg) · [180–315°](validacao/vegetacao/mapa-dia-2.jpg) | [Três instantes](validacao/vegetacao/vento-dia.jpg) |
| Floresta / Jungle | 3.18 m | 3.98 | [0–135°](validacao/vegetacao/mapa-floresta-1.jpg) · [180–315°](validacao/vegetacao/mapa-floresta-2.jpg) | [Três instantes](validacao/vegetacao/vento-floresta.jpg) |
| Jardim dos Ventos | 2.12 m | 2.65 | [0–135°](validacao/vegetacao/mapa-ventos-1.jpg) · [180–315°](validacao/vegetacao/mapa-ventos-2.jpg) | [Três instantes](validacao/vegetacao/vento-ventos.jpg) |
| Deserto | 2.36 m | 2.95 | [0–135°](validacao/vegetacao/mapa-deserto-1.jpg) · [180–315°](validacao/vegetacao/mapa-deserto-2.jpg) | [Três instantes](validacao/vegetacao/vento-deserto.jpg) |

[bosque.py](graficos/bosque.py) instancia as árvores dos canteiros, clareira, oásis, ilhas e horizonte. As cinco palmeiras ocupam a margem do oásis. A seleção de detalhe usa a distância à câmera em relação à altura da árvore. O descarte contra os seis planos da câmera inclui a extensão da copa. O código agrupa instâncias por modelo e seed e reutiliza os buffers entre quadros. As folhas que já caíam na Praça e no Jardim agora partem da altura da nova copa. Os demais modelos da biblioteca ficam na galeria.

## Catálogo com prova visual

Todos os modelos estão em [vegetacao.py](graficos/vegetacao.py). Use `criar_modelo(nome, seed=1, lod=False)`, informando o nome exato da tabela. O retorno pode ser enviado a `gpu.malha` ou `gpu.lote`. Use uma matriz por instância para posição, orientação e escala. As árvores ocupam uma unidade de altura antes dessa transformação. As outras plantas ocupam uma unidade em sua maior dimensão. As contagens abaixo são triângulos da seed 1.

| Feito | Modelo | Triângulos | LOD distante | Animação na galeria | Captura |
|---|---|---:|---:|---|---|
| ✓ | Carvalho | 19778 | 3102 | Balanço de galhos e pecíolos | [Três ângulos](validacao/vegetacao/modelo-01.jpg) |
| ✓ | Árvore de floresta | 19778 | 3102 | Balanço de galhos e pecíolos | [Três ângulos](validacao/vegetacao/modelo-02.jpg) |
| ✓ | Figueira de selva | 19994 | 3318 | Balanço de galhos e pecíolos | [Três ângulos](validacao/vegetacao/modelo-03.jpg) |
| ✓ | Palmeira | 7320 | 1848 | Balanço de galhos e pecíolos | [Três ângulos](validacao/vegetacao/modelo-04.jpg) |
| ✓ | Árvore de ilha | 19778 | 3102 | Balanço de galhos e pecíolos | [Três ângulos](validacao/vegetacao/modelo-05.jpg) |
| ✓ | Árvore ancestral | 20268 | 3592 | Balanço de galhos e pecíolos | [Três ângulos](validacao/vegetacao/modelo-06.jpg) |
| ✓ | Folha solta | 24 | — | Queda, deriva e giro | [Três ângulos](validacao/vegetacao/modelo-07.jpg) |
| ✓ | Arbusto | 5512 | — | Flexão dos ramos | [Três ângulos](validacao/vegetacao/modelo-08.jpg) |
| ✓ | Margaridas | 3924 | — | Flexão das hastes e pétalas | [Três ângulos](validacao/vegetacao/modelo-09.jpg) |
| ✓ | Papoulas | 2196 | — | Flexão das hastes e pétalas | [Três ângulos](validacao/vegetacao/modelo-10.jpg) |
| ✓ | Campânulas | 2124 | — | Flexão das corolas | [Três ângulos](validacao/vegetacao/modelo-11.jpg) |
| ✓ | Cipó | 728 | — | Flexão do caule e das folhas | [Três ângulos](validacao/vegetacao/modelo-12.jpg) |
| ✓ | Samambaia | 8064 | — | Balanço das frondes | [Três ângulos](validacao/vegetacao/modelo-13.jpg) |
| ✓ | Grama | 1392 | — | Inclinação das lâminas | [Três ângulos](validacao/vegetacao/modelo-14.jpg) |
| ✓ | Cogumelos | 1344 | — | Flexão do conjunto | [Três ângulos](validacao/vegetacao/modelo-15.jpg) |
| ✓ | Algas | 3294 | — | Corrente e oscilação das lâminas | [Três ângulos](validacao/vegetacao/modelo-16.jpg) |
| ✓ | Coral ramificado | 1764 | — | Oscilação do conjunto | [Três ângulos](validacao/vegetacao/modelo-17.jpg) |
| ✓ | Coral em leque | 3556 | — | Oscilação do leque | [Três ângulos](validacao/vegetacao/modelo-18.jpg) |
| ✓ | Mandacaru | 3460 | — | Flexão e tremor das flores | [Três ângulos](validacao/vegetacao/modelo-19.jpg) |
| ✓ | Palma florida | 3460 | — | Flexão e tremor das flores | [Três ângulos](validacao/vegetacao/modelo-20.jpg) |
| ✓ | Pétalas | 96 | — | Queda e rotação | [Três ângulos](validacao/vegetacao/modelo-21.jpg) |

Na revisão das primeiras pranchas, a palma recebeu segmentos achatados e flores mais legíveis. A nervura e a superfície dobrada da folha solta ganharam detalhes. A ancestral recebeu contrafortes torcidos e a figueira, raízes suspensas e cipós entre ramos. As algas receberam lâminas laterais e vesículas. As capturas finais incluem uma vista inferior e vento forte.

## Técnicas

- Aulas 15–17 e 26. Vértices em buffers OpenGL, shader e iluminação de material em [renderizador.py](graficos/renderizador.py).
- Aulas 20–24. Matrizes de instância e rotação em torno de um pivô, varredura de perfis e deformação em [vegetacao.py](graficos/vegetacao.py) e [bosque.py](graficos/bosque.py). Aula 25 para a trajetória das folhas soltas em [efeitos.py](graficos/efeitos.py).
- Extensões. A varredura de anéis transporta um eixo lateral de uma seção para a seguinte para formar troncos e cipós curvos. Cores por vértice, frisos e padrões procedurais diferenciam casca, borda e nervura. A transmissão difusa aproxima a luz que atravessa o limbo. O instancing compartilha a geometria entre árvores. A seleção por distância e o descarte de instâncias fora da câmera reduzem os vértices processados.

## Desempenho e qualidade

Intel UHD Graphics, 1100 × 800, qualidade Normal, partida inicial, sem chuva e sem sincronização vertical. Média de 100 quadros após aquecimento, incluindo atualização, desenho e sincronização final da GPU. Medição local, sem equiparar o método ao histórico da Fase 1.

| Mapa | FPS medido |
|---|---:|
| Praça | 83,7 |
| Templo das Marés | 80,1 |
| Salão das Lanternas | 73,7 |
| Jardim dos Ventos | 91,7 |
| Observatório das Órbitas | 85,0 |
| Floresta / Jungle | 91,1 |
| Deserto | 113,3 |
| Faroeste | 105,1 |

Os três perfis usam distâncias de projeção de 46 / 62 / 92 m. Aumentam a densidade de chuva e partículas, a definição de sombras, reflexos da água, atmosfera e pós-processamento de fotografia e cinemáticas. A posição e a escala da vegetação são comuns aos três. Os parâmetros completos estão em [jogo/configuracao.py](jogo/configuracao.py).


[Visão geral dos 21 modelos](validacao/vegetacao/previa.jpg) · [Medição bruta](validacao/vegetacao/desempenho.json)

## Fase 2B — Céu e astros

[Prancha geral dos 21 modelos](validacao/ceu/previa.jpg) · [Contagem e FPS por modelo](validacao/ceu/catalogo.json) · [FPS dos oito mapas](validacao/ceu/desempenho.json)

**Galeria.** Na raiz, execute `python -m galerias.galeria_ceu`. As setas selecionam o modelo, **S** troca a seed, **Espaço** pausa ou retoma, **L** alterna entre os níveis próximo e distante. Arraste para orbitar, use a roda para aproximar e **Esc** para sair. As cenas dos mapas continuam usando os céus anteriores à integração.

**Instanciação e escala.** Com o contexto OpenGL 3.3 ativo, crie `ceu = Ceu()` de [graficos/celeste/render.py](graficos/celeste/render.py). Chame `ceu.selecionar(tipo, seed=1, lod=False)` com o identificador abaixo. `ceu.instancias(matrizes)` recebe matrizes 4 × 4 de posição, orientação e escala de um lote do mesmo modelo e seed. A identidade é a instância inicial. Desenhe com `ceu.desenhar(projecao, vista, tempo_em_segundos)` em uma passagem de céu e finalize com `ceu.liberar()` antes de fechar o contexto. O material estelar usa quadriláteros voltados para a câmera. Os outros materiais usam um domínio local de −1 a +1 por eixo. A matriz define o tamanho aparente no céu. A altura de referência da mesa segue em 0,80 m.

**Orçamentos.** Cada volume ou sistema planetário usa 12 triângulos de suporte. O shader determina a silhueta, as superfícies e a densidade dentro desse domínio. Cada estrela usa dois triângulos. Para os gases, o LOD próximo usa campos de 80³ e até 48 amostras por raio. O distante usa 48³ e até 24 amostras. As estrelas mantidas no LOD distante conservam posição, cor e fase. A superfície dos planetas tem interseção analítica nos dois níveis. As contagens abaixo são por instância.

| Feito | Modelo e identificador | Animação | Triângulos próximo / distante | FPS próximo / distante | Captura |
|---|---|---|---:|---:|---|
| ✓ | Cúmulos (`cumulos`) | Advecção da densidade | 12 / 12 | 181,1 / 306,4 | [Três vistas](validacao/ceu/cumulos.jpg) |
| ✓ | Cirros (`cirros`) | Advecção da densidade | 12 / 12 | 180,9 / 287,9 | [Três vistas](validacao/ceu/cirros.jpg) |
| ✓ | Nuvens de fim de tarde (`poente`) | Advecção da densidade | 12 / 12 | 174,4 / 306,0 | [Três vistas](validacao/ceu/poente.jpg) |
| ✓ | Mar de nuvens (`mar`) | Advecção da densidade | 12 / 12 | 150,4 / 236,0 | [Três vistas](validacao/ceu/mar.jpg) |
| ✓ | Sol (`sol`) | Granulação, corona e raios | 12 / 12 | 633,6 / 543,8 | [Três vistas](validacao/ceu/sol.jpg) |
| ✓ | Lua (`lua`) | Rotação e relevo das crateras | 12 / 12 | 1101,9 / 560,1 | [Três vistas](validacao/ceu/lua.jpg) |
| ✓ | Campo de estrelas (`estrelas`) | Cintilação por estrela | 1280 / 640 | 3160,9 / 2335,4 | [Três vistas](validacao/ceu/estrelas.jpg) |
| ✓ | Aurora (`aurora`) | Ondulação da cortina | 212 / 112 | 156,5 / 265,9 | [Três vistas](validacao/ceu/aurora.jpg) |
| ✓ | Nebulosa (`nebulosa`) | Deriva dos filamentos | 492 / 252 | 143,1 / 213,9 | [Três vistas](validacao/ceu/nebulosa.jpg) |
| ✓ | Galáxia espiral (`galaxia`) | Rotação diferencial dos braços | 3612 / 1812 | 157,9 / 266,2 | [Três vistas](validacao/ceu/galaxia.jpg) |
| ✓ | Gigante gasoso (`gasoso`) | Rotação das bandas e vórtices | 12 / 12 | 856,8 / 771,4 | [Três vistas](validacao/ceu/gasoso.jpg) |
| ✓ | Planeta rochoso (`rochoso`) | Rotação da crosta | 12 / 12 | 1054,2 / 595,4 | [Três vistas](validacao/ceu/rochoso.jpg) |
| ✓ | Planeta com anéis (`aneis`) | Rotação e sombra dos anéis | 12 / 12 | 1093,5 / 443,2 | [Três vistas](validacao/ceu/aneis.jpg) |
| ✓ | Planeta com luas (`luas`) | Rotação e órbitas inclinadas | 12 / 12 | 581,0 / 397,6 | [Três vistas](validacao/ceu/luas.jpg) |
| ✓ | Planeta com atmosfera (`atmosfera`) | Nuvens em rotação e limbo iluminado | 12 / 12 | 438,5 / 572,1 | [Três vistas](validacao/ceu/atmosfera.jpg) |
| ✓ | Asteroides (`asteroides`) | Rotação irregular dos fragmentos | 12 / 12 | 200,4 / 220,2 | [Três vistas](validacao/ceu/asteroides.jpg) |
| ✓ | Cometa (`cometa`) | Núcleo, coma e duas caudas | 12 / 12 | 88,3 / 158,4 | [Três vistas](validacao/ceu/cometa.jpg) |
| ✓ | Meteoro (`meteoro`) | Entrada, ablação e fragmentação | 12 / 12 | 88,1 / 155,9 | [Três vistas](validacao/ceu/meteoro.jpg) |
| ✓ | Estrela cadente (`cadente`) | Travessia e extinção do rastro | 12 / 12 | 93,6 / 150,5 | [Três vistas](validacao/ceu/cadente.jpg) |
| ✓ | Arco-íris (`arco`) | Variação da névoa | 12 / 12 | 82,5 / 149,6 | [Três vistas](validacao/ceu/arco.jpg) |
| ✓ | Raios entre nuvens (`raios`) | Advecção da densidade | 12 / 12 | 147,3 / 304,2 | [Três vistas](validacao/ceu/raios.jpg) |

### Revisão visual e técnicas

- As primeiras capturas mostraram densidade residual nos cantos do volume dos cúmulos. A correção limita a densidade aos lóbulos da nuvem e suaviza a borda. Os cirros ganharam filamentos alongados. O mar de nuvens ganhou ondulações menores em uma camada mais rasa. No poente, as camadas receberam alturas e iluminação próprias. Os feixes usam aberturas e intensidades diferentes.
- A Lua combina bacias, bordas elevadas e mares escuros em um mapa de relevo com 235 impactos por seed. As crateras menores ganharam variação de tamanho, e o relevo perde luz do outro lado do terminador. No planeta com anéis, o disco, a divisão entre anéis e a sombra sobre o planeta dependem da direção da luz.
- A separação angular dos asteroides foi ampliada após a revisão da primeira prancha. O cometa mostra núcleo, coma e caudas de gás e poeira com curvaturas diferentes. O meteoro solta fragmentos. A estrela cadente deixa um traço curto que se extingue. O arco primário passou a apresentar vermelho na borda externa e o secundário tem as faixas invertidas.
- **Técnicas das Aulas 14–20 e 26.** Matrizes de modelo, vista e projeção, coordenadas locais, texturas, shaders e iluminação direcional. Aplicações em [volume.vert](graficos/celeste/volume.vert), [render.py](graficos/celeste/render.py) e [materiais.frag](graficos/celeste/materiais.frag).
- **Extensões.** [volumes.py](graficos/celeste/volumes.py) combina grades de ruído em várias escalas e acumula densidade na direção da luz para sombrear o interior das nuvens. [materiais.frag](graficos/celeste/materiais.frag) amostra esse campo ao longo do raio da câmera e acumula opacidade e luz. Usa ruído na densidade da nebulosa e nos braços da galáxia, relevo derivado das crateras e um campo de distância para a silhueta irregular dos asteroides. [render.py](graficos/celeste/render.py) compartilha os buffers de geometria, desenha as estrelas em lotes na GPU e ordena instâncias transparentes pela câmera.

### Validação e FPS

Execute `python -B -m verificadores.verificar_ceu` para reproduzir a entrega. `--somente galeria` recria as 21 pranchas e mede os modelos nos dois níveis. `--somente mapas` mede as partidas. Cada prancha reúne três capturas de 480 × 480 diretamente do framebuffer. O verificador também renderiza uma segunda seed e testa se a imagem muda.

Medição na Intel(R) UHD Graphics, sem sincronização vertical, a 1100 × 800. Na galeria, cada número é a média de 60 quadros de um modelo isolado, após aquecimento. Nos mapas, são 100 quadros por partida inicial em qualidade Normal, incluindo atualização e desenho. Os FPS da partida medem o cenário existente. A galeria e a partida têm cargas diferentes.

| Mapa | FPS Normal |
|---|---:|
| Praça diurna | 66,8 |
| Templo das Marés | 63,4 |
| Salão das Lanternas Suspensas | 86,9 |
| Jardim dos Ventos | 69,9 |
| Observatório das Órbitas | 56,8 |
| Floresta · Jungle | 123,0 |
| Deserto | 127,8 |
| Faroeste | 118,4 |

- [x] Biblioteca 2B, variação por seed, controle de animação, LOD, revisão visual e três ângulos por modelo.
- [ ] Integração dos modelos celestes nos mapas aguarda a fase correspondente.

## Fase 2C — Estruturas e monumentos

[Prancha geral](validacao/estruturas/previa.jpg) · [Medição da galeria](validacao/estruturas/catalogo.json) · [Medição dos mapas](validacao/estruturas/desempenho.json)

Execute `python -m galerias.galeria_estruturas`. As setas trocam o modelo, S troca a seed, L alterna o detalhe e Espaço pausa a animação. Arraste para orbitar e use a roda para aproximar. Execute `python -B -m verificadores.verificar_estruturas` para regenerar as pranchas e medir a galeria.

Em [estruturas.py](graficos/estruturas.py), `construir(nome, seed=1, lod=False)` devolve a malha fixa, a malha móvel, seu pivô local e o eixo de rotação. Use `gpu.malha` ou `gpu.lote` com as matrizes das instâncias. Na peça móvel, componha a matriz da instância com a translação ao pivô e a rotação. As alturas de autoria estão em metros em `ALTURAS_M`. Na integração futura com a cena legada, aplique a conversão de metros da Fase 1. A seed varia proporções horizontais e tons dos componentes. Nas ilhas também varia o relevo. O detalhe distante reduz as subdivisões de superfícies curvas.

| Feito | Modelo | Altura (m) | Triângulos próximo / distante | Movimento | Prova |
|---|---|---:|---:|---|---|
| ✓ | Pirâmide | 12 | 1344 / 1344 | Estático | [Três vistas](validacao/estruturas/modelo-01.jpg) |
| ✓ | Obelisco | 5 | 604 / 604 | Estático | [Três vistas](validacao/estruturas/modelo-02.jpg) |
| ✓ | Esfinge | 4.8 | 14548 / 6324 | Estático | [Três vistas](validacao/estruturas/modelo-03.jpg) |
| ✓ | Colunata em ruínas | 4.2 | 1204 / 564 | Estático | [Três vistas](validacao/estruturas/modelo-04.jpg) |
| ✓ | Arco do templo | 5.1 | 1324 / 684 | Estático | [Três vistas](validacao/estruturas/modelo-05.jpg) |
| ✓ | Arco do salão | 4.3 | 1828 / 1188 | Estático | [Três vistas](validacao/estruturas/modelo-06.jpg) |
| ✓ | Farol | 13 | 1048 / 856 | Rotação em Y | [Três vistas](validacao/estruturas/modelo-07.jpg) |
| ✓ | Moinho | 8 | 604 / 476 | Rotação em Z | [Três vistas](validacao/estruturas/modelo-08.jpg) |
| ✓ | Pagode | 9 | 628 / 564 | Estático | [Três vistas](validacao/estruturas/modelo-09.jpg) |
| ✓ | Saloon | 5.8 | 1648 / 1648 | Estático | [Três vistas](validacao/estruturas/modelo-10.jpg) |
| ✓ | Telégrafo | 5.2 | 1728 / 1728 | Estático | [Três vistas](validacao/estruturas/modelo-11.jpg) |
| ✓ | Estação | 5.4 | 2084 / 1572 | Estático | [Três vistas](validacao/estruturas/modelo-12.jpg) |
| ✓ | Armazém | 4.6 | 1444 / 1444 | Estático | [Três vistas](validacao/estruturas/modelo-13.jpg) |
| ✓ | Locomotiva | 3.9 | 2120 / 1512 | Estático | [Três vistas](validacao/estruturas/modelo-14.jpg) |
| ✓ | Vagão de passageiros | 3.6 | 744 / 744 | Estático | [Três vistas](validacao/estruturas/modelo-15.jpg) |
| ✓ | Vagão de carga | 2.8 | 672 / 672 | Estático | [Três vistas](validacao/estruturas/modelo-16.jpg) |
| ✓ | Trilhos | 0.23 | 132 / 132 | Estático | [Três vistas](validacao/estruturas/modelo-17.jpg) |
| ✓ | Bote | 0.65 | 1476 / 1476 | Estático | [Três vistas](validacao/estruturas/modelo-18.jpg) |
| ✓ | Barco à vela | 4.8 | 1586 / 1586 | Estático | [Três vistas](validacao/estruturas/modelo-19.jpg) |
| ✓ | Escuna | 8.7 | 1696 / 1696 | Estático | [Três vistas](validacao/estruturas/modelo-20.jpg) |
| ✓ | Balão | 12 | 10892 / 4748 | Estático | [Três vistas](validacao/estruturas/modelo-21.jpg) |
| ✓ | Dirigível | 14 | 10928 / 4784 | Estático | [Três vistas](validacao/estruturas/modelo-22.jpg) |
| ✓ | Nave alienígena | 3.8 | 15456 / 6624 | Estático | [Três vistas](validacao/estruturas/modelo-23.jpg) |
| ✓ | Estação espacial | 18 | 2368 / 1216 | Estático | [Três vistas](validacao/estruturas/modelo-24.jpg) |
| ✓ | Satélite | 2.1 | 744 / 520 | Estático | [Três vistas](validacao/estruturas/modelo-25.jpg) |
| ✓ | Portal | 6 | 55040 / 23808 | Rotação em Z | [Três vistas](validacao/estruturas/modelo-26.jpg) |
| ✓ | Ilha flutuante | 7.2 | 7438 / 3342 | Estático | [Três vistas](validacao/estruturas/modelo-27.jpg) |
| ✓ | Ponte de corda | 2.6 | 2752 / 2752 | Estático | [Três vistas](validacao/estruturas/modelo-28.jpg) |
| ✓ | Lanterna | 0.48 | 252 / 252 | Estático | [Três vistas](validacao/estruturas/modelo-29.jpg) |
| ✓ | Poste | 3.2 | 420 / 324 | Estático | [Três vistas](validacao/estruturas/modelo-30.jpg) |
| ✓ | Chafariz | 2.1 | 3584 / 1536 | Estático | [Três vistas](validacao/estruturas/modelo-31.jpg) |
| ✓ | Barril | 0.94 | 924 / 828 | Estático | [Três vistas](validacao/estruturas/modelo-32.jpg) |
| ✓ | Cerca | 1.2 | 2176 / 2176 | Estático | [Três vistas](validacao/estruturas/modelo-33.jpg) |
| ✓ | Catavento | 1.8 | 312 / 216 | Rotação em Y | [Três vistas](validacao/estruturas/modelo-34.jpg) |
| ✓ | Tocha | 1.6 | 4760 / 2040 | Estático | [Três vistas](validacao/estruturas/modelo-35.jpg) |
| ✓ | Hieróglifos | 3.4 | 9244 / 4636 | Estático | [Três vistas](validacao/estruturas/modelo-36.jpg) |
| ✓ | Pavilhão do oásis | 3.8 | 172 / 172 | Estático | [Três vistas](validacao/estruturas/modelo-37.jpg) |
| ✓ | Aeroplano | 2.9 | 5696 / 2624 | Rotação em Z | [Três vistas](validacao/estruturas/modelo-38.jpg) |
| ✓ | Buraco negro | 8 | 34432 / 15488 | Rotação em Y | [Três vistas](validacao/estruturas/modelo-39.jpg) |
| ✓ | Poço do oásis | 2.4 | 1416 / 680 | Estático | [Três vistas](validacao/estruturas/modelo-40.jpg) |
| ✓ | Oficina do Faroeste | 4.7 | 2036 / 2036 | Estático | [Três vistas](validacao/estruturas/modelo-41.jpg) |

**Revisão visual.** As pranchas iniciais revelaram degraus no contorno dos cascos e pouca distinção entre as fachadas comerciais. Os barcos receberam seções contínuas, amuradas e velas curvas. As fachadas receberam letreiros, janelas traseiras, varanda, relógio de estação ou portas de oficina. A locomotiva ganhou bielas e grade dianteira. A esfinge recebeu faixas no toucado e dedos nas patas.

**Técnicas.** Transformações e hierarquias das Aulas 14 e 20, revolução e modelagem composta das Aulas 22–23 e iluminação da Aula 26. As extensões incluem extrusão por seções nos cascos, geometria de letreiros gerada a partir de uma máscara de texto e instâncias com variação determinística. A [galeria](galerias/galeria_estruturas.py) mostra o pivô em funcionamento e usa mistura aditiva no feixe do farol.

**Desempenho.** Intel UHD Graphics, 1100 × 800, sem sincronização vertical. A galeria mede 30 quadros por modelo próximo. As partidas medem 100 quadros por mapa em qualidade Normal. Os controles dos perfis estão na seção de qualidade da Fase 2A.

| Mapa | FPS Normal |
|---|---:|
| Praça diurna | 99.3 |
| Templo das Marés | 91.7 |
| Salão das Lanternas Suspensas | 79.7 |
| Jardim dos Ventos | 112.3 |
| Observatório das Órbitas | 69.5 |
| Floresta · Jungle | 109.4 |
| Deserto | 139.8 |
| Faroeste | 107.2 |

- [x] Capturas da galeria, catálogo, escala e teste das três configurações gráficas da Fase 1.

## Fase 2D — Fauna

[Prancha geral](validacao/fauna/previa.jpg) · [Medição da galeria](validacao/fauna/catalogo.json) · [Medição dos mapas](validacao/fauna/desempenho.json)

Execute `python -m galerias.galeria_fauna`. As setas selecionam o animal, **S** muda a seed, **A** alterna atividade e repouso, **Espaço** congela ou retoma o tempo e **L** troca o nível de detalhe. Arraste para orbitar e use a roda para aproximar. Execute `python -B -m verificadores.verificar_fauna` para reproduzir as capturas, testar a animação e medir os oito mapas.

**Instanciação e escala.** Em [fauna.py](graficos/fauna.py), `construir(nome, seed=1, lod=False)` retorna a malha de repouso, o modo de animação, o fator em metros por unidade local e as matrizes do grupo. Use `gpu.lote(animal.malha, animal.matrizes)` e o método `GPUFauna.exibir` de [rig_fauna.py](graficos/rig_fauna.py). Na galeria, o enquadramento automático permite examinar desde o vaga-lume até a jubarte. Para posicionamento métrico futuro, multiplique o conjunto inteiro por `animal.metros`, incluindo a separação dos indivíduos. A seed varia proporções e pigmentação, além do espaçamento, rumo e tamanho dentro dos bandos. As contagens abaixo são por indivíduo.

| Feito | Modelo | Movimento | Indivíduos | m/unidade | Triângulos próximo / distante | Capturas |
|---|---|---|---:|---:|---:|---|
| ✓ | Peixe-palhaço | Onda lateral até a cauda | 1 | 0.085 | 4680 / 2340 | [Três vistas](validacao/fauna/modelo-01.jpg) |
| ✓ | Peixe-cirurgião | Onda lateral até a cauda | 1 | 0.14 | 4680 / 2340 | [Três vistas](validacao/fauna/modelo-02.jpg) |
| ✓ | Sardinha | Onda lateral até a cauda | 1 | 0.1 | 4680 / 2340 | [Três vistas](validacao/fauna/modelo-03.jpg) |
| ✓ | Cardume | Onda lateral até a cauda | 15 | 0.1 | 4680 / 2340 | [Três vistas](validacao/fauna/modelo-04.jpg) |
| ✓ | Baleia-jubarte | Ondulação vertical do pedúnculo e da cauda | 1 | 6.5 | 19320 / 9660 | [Três vistas](validacao/fauna/modelo-05.jpg) |
| ✓ | Golfinho | Ondulação vertical do pedúnculo e da cauda | 1 | 1.2 | 4760 / 2380 | [Três vistas](validacao/fauna/modelo-06.jpg) |
| ✓ | Arraia | Ondulação das nadadeiras | 1 | 0.7 | 2920 / 1460 | [Três vistas](validacao/fauna/modelo-07.jpg) |
| ✓ | Tartaruga-marinha | Ondulação das nadadeiras | 1 | 0.56 | 13760 / 6880 | [Três vistas](validacao/fauna/modelo-08.jpg) |
| ✓ | Água-viva | Pulso do sino e oscilação dos tentáculos | 1 | 0.17 | 6760 / 3380 | [Três vistas](validacao/fauna/modelo-09.jpg) |
| ✓ | Gaivota | Batida bilateral das asas | 1 | 0.34 | 10720 / 5360 | [Três vistas](validacao/fauna/modelo-10.jpg) |
| ✓ | Pombo | Batida bilateral das asas | 1 | 0.19 | 11360 / 5680 | [Três vistas](validacao/fauna/modelo-11.jpg) |
| ✓ | Andorinha | Batida bilateral das asas | 1 | 0.13 | 10720 / 5360 | [Três vistas](validacao/fauna/modelo-12.jpg) |
| ✓ | Arara | Batida bilateral das asas | 1 | 0.39 | 12240 / 6120 | [Três vistas](validacao/fauna/modelo-13.jpg) |
| ✓ | Macaco | Marcha alternada e respiração | 1 | 0.43 | 9560 / 4780 | [Três vistas](validacao/fauna/modelo-14.jpg) |
| ✓ | Cavalo | Marcha alternada e respiração | 1 | 0.99 | 16200 / 8100 | [Três vistas](validacao/fauna/modelo-15.jpg) |
| ✓ | Camelo | Marcha alternada e respiração | 1 | 1.18 | 11720 / 5860 | [Três vistas](validacao/fauna/modelo-16.jpg) |
| ✓ | Borboleta | Batida das asas | 1 | 0.06 | 3552 / 1824 | [Três vistas](validacao/fauna/modelo-17.jpg) |
| ✓ | Vaga-lume | Batida das asas e pulsação luminosa | 1 | 0.014 | 3280 / 1640 | [Três vistas](validacao/fauna/modelo-18.jpg) |
| ✓ | Pedestres | Marcha alternada e respiração | 3 | 0.91 | 11280 / 5640 | [Três vistas](validacao/fauna/modelo-19.jpg) |
| ✓ | Revoada | Batida bilateral das asas | 9 | 0.13 | 10720 / 5360 | [Três vistas](validacao/fauna/modelo-20.jpg) |

**Revisão.** As primeiras vistas laterais escondiam parte da cauda da baleia e da envergadura das aves. Foram acrescentadas vistas superiores e inferiores, refinados o rostro e os sulcos ventrais da jubarte, o contorno das placas da tartaruga, as diferenças de plumagem e as asas pigmentadas da borboleta. Os pedestres têm proporções, roupas e fases de marcha diferentes.

**Técnicas.** A biblioteca aplica as transformações das Aulas 14 e 20, seções paramétricas das Aulas 22–23 e normais para iluminação da Aula 26. Como extensões, o vertex shader usa coordenadas locais e grupos de articulação para fazer a deformação variar ao longo do corpo, rotacionar asas na raiz e movimentar membros. Ele estima as normais da pose deformada com duas tangentes. O cardume de 15 sardinhas e a revoada de nove andorinhas compartilham a geometria; cada instância recebe sua fase de movimento na GPU. O nível distante reduz a subdivisão da geometria mantendo todos os indivíduos.

**Validação.** Vinte modelos em três vistas e dois níveis de detalhe. O verificador compara imagens na mesma câmera para confirmar que o quadro se repete com o tempo fixo e muda quando a animação avança. Escala, navegação da câmera e três perfis gráficos passaram no teste da Fase 1. A galeria mede 60 quadros animados por modelo. As medições de partida usam 100 quadros por mapa, perfil Normal, 1100 × 800, Intel UHD Graphics e sincronização vertical desligada.

| Mapa | FPS Normal |
|---|---:|
| Praça diurna | 41.9 |
| Templo das Marés | 64.5 |
| Salão das Lanternas Suspensas | 58.0 |
| Jardim dos Ventos | 47.3 |
| Observatório das Órbitas | 54.1 |
| Floresta · Jungle | 60.5 |
| Deserto | 76.4 |
| Faroeste | 77.5 |

- [x] Modelagem, variação por seed, dois níveis de detalhe, animação, catálogo e 60 vistas.

## Fase 2E — Efeitos visuais e água

[Prancha geral](validacao/efeitos/previa.jpg) · [Catálogo e FPS da galeria](validacao/efeitos/catalogo.json) · [FPS dos mapas](validacao/efeitos/desempenho.json)

Execute `python -m galerias.galeria_efeitos`. As setas percorrem os 27 efeitos, S varia a seed, L alterna detalhe próximo e distante e Espaço congela ou retoma o tempo. Arraste para orbitar e use a roda para aproximar. As três vistas de cada prancha usam a mesma seed em instantes diferentes.

**Instanciar.** Com um contexto OpenGL 3.3 ativo, crie `gpu = GPUEfeitos()` de [render.py](graficos/efeitos_ambientais/render.py). Use `gpu.selecionar(tipo, seed=1, lod=False)`, depois `gpu.exibir(projecao, vista, tempo_em_segundos, matriz)`. A matriz posiciona, orienta e dimensiona o emissor. Reutilize o mesmo recurso para as cópias, desenhando volumes transparentes distantes antes dos próximos. Libere com `gpu.liberar()` antes de fechar o contexto. [O catálogo de autoria](graficos/efeitos_ambientais/__init__.py) define metros por unidade local. Em cada eixo o domínio de referência vai de −1 a +1. São escalas visuais configuráveis, inclusive para a miniatura da supernova. Na futura integração aplica-se também a conversão do mundo legado.

**Orçamento.** A tabela conta triângulos efetivamente submetidos por emissão e por quadro, incluindo instâncias de partículas e passagens complementares. Um volume usa 12 triângulos para limitar o domínio; seu custo principal está nas amostras do shader. Os FPS são do efeito isolado a 1100 × 800, sem VSync, média de 60 quadros animados depois de aquecimento.

| Feito | Modelo e tipo | Movimento | m/unidade | Triângulos próximo / distante | FPS próximo / distante | Prova |
|---|---|---|---:|---:|---:|---|
| ✓ | Oceano (`oceano`) | Ondas cruzadas e espuma nas cristas | 16 | 11552 / 2048 | 553,3 / 723,1 | [Três vistas](validacao/efeitos/modelo-01.jpg) |
| ✓ | Rio (`rio`) | Corrente sinuosa, margens espumosas e leito | 6 | 23104 / 4096 | 575,0 / 868,7 | [Três vistas](validacao/efeitos/modelo-02.jpg) |
| ✓ | Lago (`lago`) | Ondas curtas sobre fundo visível | 8 | 23104 / 4096 | 747,7 / 902,5 | [Três vistas](validacao/efeitos/modelo-03.jpg) |
| ✓ | Cachoeira (`cachoeira`) | Lâminas de água estriadas e dissipação em névoa | 10 | 11564 / 2060 | 127,7 / 176,4 | [Três vistas](validacao/efeitos/modelo-04.jpg) |
| ✓ | Onda do templo (`onda`) | Crista alta viajante com espuma | 12 | 11552 / 2048 | 1042,0 / 1145,3 | [Três vistas](validacao/efeitos/modelo-05.jpg) |
| ✓ | Splash (`splash`) | Coroa, gotas balísticas e anéis de impacto | 0,8 | 8652 / 2278 | 1208,1 / 1451,6 | [Três vistas](validacao/efeitos/modelo-06.jpg) |
| ✓ | Gotas (`gotas`) | Queda acelerada, impacto e ondulação | 0,65 | 170 / 84 | 1865,1 / 1025,8 | [Três vistas](validacao/efeitos/modelo-07.jpg) |
| ✓ | Jato alto (`jato_alto`) | Coluna estreita com ápice alto e retorno | 1,8 | 1300 / 650 | 606,1 / 788,0 | [Três vistas](validacao/efeitos/modelo-08.jpg) |
| ✓ | Jato baixo (`jato_baixo`) | Arco baixo com dispersão lateral | 0,8 | 840 / 420 | 977,1 / 1211,7 | [Três vistas](validacao/efeitos/modelo-09.jpg) |
| ✓ | Chuva (`chuva`) | Gotas inclinadas e ondulações ao cair | 3 | 1080 / 540 | 1213,0 / 1669,7 | [Três vistas](validacao/efeitos/modelo-10.jpg) |
| ✓ | Névoa volumétrica (`nevoa`) | Deriva e turbulência em volume | 8 | 12 / 12 | 96,7 / 145,3 | [Três vistas](validacao/efeitos/modelo-11.jpg) |
| ✓ | Raios de luz (`raios`) | Feixes com densidade de ar variável | 6 | 12 / 12 | 69,9 / 104,2 | [Três vistas](validacao/efeitos/modelo-12.jpg) |
| ✓ | Poeira (`poeira`) | Transporte de pó em suspensão | 1,4 | 1040 / 520 | 1024,6 / 977,7 | [Três vistas](validacao/efeitos/modelo-13.jpg) |
| ✓ | Areia ao vento (`areia`) | Grãos em faixas rasantes de vento | 2 | 1580 / 790 | 1266,3 / 1372,5 | [Três vistas](validacao/efeitos/modelo-14.jpg) |
| ✓ | Tumbleweed (`tumbleweed`) | Rolamento e pequenos saltos | 0,65 | 7800 / 3840 | 868,5 / 811,6 | [Três vistas](validacao/efeitos/modelo-15.jpg) |
| ✓ | Fogos de artifício (`fogos`) | Expansão, queda e extinção dos rastros | 9 | 2600 / 1300 | 1065,1 / 1201,6 | [Três vistas](validacao/efeitos/modelo-16.jpg) |
| ✓ | Foguete (`foguete`) | Ascensão e exaustão incandescente | 1 | 494 / 364 | 1291,9 / 1019,8 | [Três vistas](validacao/efeitos/modelo-17.jpg) |
| ✓ | Fumaça de trem (`fumaca`) | Pluma ascendente com deriva e pulsos | 2 | 12 / 12 | 97,1 / 162,3 | [Três vistas](validacao/efeitos/modelo-18.jpg) |
| ✓ | Fogo de tocha (`fogo`) | Chama afilada com núcleo quente | 0,36 | 12 / 12 | 107,0 / 149,6 | [Três vistas](validacao/efeitos/modelo-19.jpg) |
| ✓ | Faíscas (`faiscas`) | Emissão, deriva e extinção | 0,45 | 360 / 180 | 1441,4 / 1423,2 | [Três vistas](validacao/efeitos/modelo-20.jpg) |
| ✓ | Bioluminescência (`bioluz`) | Pulsos luminosos em correntes | 1 | 840 / 420 | 1427,8 / 903,9 | [Três vistas](validacao/efeitos/modelo-21.jpg) |
| ✓ | Feixe do farol (`farol`) | Varredura angular | 5 | 12 / 12 | 62,7 / 101,0 | [Três vistas](validacao/efeitos/modelo-22.jpg) |
| ✓ | Feixe da nave (`nave`) | Cone descendente pulsante | 3 | 12 / 12 | 58,6 / 104,1 | [Três vistas](validacao/efeitos/modelo-23.jpg) |
| ✓ | Supernova (`supernova`) | Expansão de casca e emissão polar | 1 | 12 / 12 | 103,2 / 163,0 | [Três vistas](validacao/efeitos/modelo-24.jpg) |
| ✓ | Relâmpago (`relampago`) | Ramificações, tremor, clarão e halo | 12 | 960 / 960 | 1362,0 / 1298,9 | [Três vistas](validacao/efeitos/modelo-25.jpg) |
| ✓ | Lanternas subindo (`lanternas`) | Ascensão, deriva e giro | 0,9 | 3304 / 1652 | 1375,9 / 867,0 | [Três vistas](validacao/efeitos/modelo-26.jpg) |
| ✓ | Folhas ao vento (`folhas`) | Queda, advecção e cambalhota | 0,45 | 840 / 136 | 1627,5 / 1209,1 | [Três vistas](validacao/efeitos/modelo-27.jpg) |

**Revisão visual.** A primeira prancha mostrou o splash como uma nuvem de gotas. A revisão acrescentou a coroa deformável e duas ondulações no impacto, concentrou a base dos jatos e ligou a dispersão à trajetória. Os fogos receberam rastros que acompanham as estrelas da explosão. A cachoeira perde opacidade antes do fim da malha e se mistura com a névoa móvel abaixo. O tumbleweed usa galhos ramificados entrelaçados e giro proporcional ao deslocamento.

**Técnicas das Aulas.** As Aulas 15–17 e 20 fundamentam os shaders, buffers e transformações. A Aula 25 fundamenta as partículas com emissão, idade, velocidade e aceleração. A Aula 27 fundamenta a superposição de ondas e o cálculo da inclinação da superfície. Ver [shader de movimento](graficos/efeitos_ambientais/efeito.vert) e [shader de material](graficos/efeitos_ambientais/efeito.frag).

**Extensões.** O material aquático aproxima o reflexo do céu e varia a reflexão com o ângulo de observação por Fresnel. O rio e o lago desenham também o leito sob a água transparente. A espuma depende da crista, da margem e do ruído. A biblioteca reutiliza o ruído periódico da Fase 2B para integrar densidade e luz ao longo dos raios da câmera. A composição usa alfa pré-multiplicado. Partículas compartilham geometria e calculam sua trajetória pelo índice de instância e pelo relógio; o número de partículas é fixo por lote. O LOD reduz a grade aquática de 76 para 32 subdivisões por lado, as amostras volumétricas de 46 para 22 e aproximadamente à metade as partículas.

**Validação.** `python -B -m verificadores.verificar_efeitos` recria as 81 vistas e as medições. Use `--somente galeria` ou `--somente mapas` para repetir uma parte. O verificador compara o framebuffer com tempo fixo, com o relógio avançado e com outra seed, e renderiza os dois níveis de detalhe. O teste de escala métrica, câmera livre e três perfis da Fase 1 também passou.

**Partidas.** Média de 100 quadros por mapa em qualidade Normal, 1100 × 800, Intel UHD Graphics. A medição inclui atualização e desenho das partidas existentes. Os 27 efeitos ficam na biblioteca de desenvolvimento. Os ajustes de qualidade por perfil estão descritos na Fase 2A.

| Mapa | FPS Normal |
|---|---:|
| Praça diurna | 35,7 |
| Templo das Marés | 49,1 |
| Salão das Lanternas Suspensas | 47,1 |
| Jardim dos Ventos | 47,2 |
| Observatório das Órbitas | 36,5 |
| Floresta · Jungle | 38,6 |
| Deserto | 60,4 |
| Faroeste | 54,9 |

- [x] Subfase 2E e biblioteca de modelos da Fase 2 concluídas.

## Fase 5 — Introdução cinematográfica

- [x] Abertura de 44 segundos pelos oito mapas, com narrativa e retorno ao tabuleiro da praça.
- [x] Pulo, repetição e preferências validados com testes/test_cinematica.py.
- [x] Prévia visual registrada em validacao/intro-fase5.jpg.

- [x] Integração dos efeitos nos mapas confirmada pelo usuário.
- Registros históricos da Fase 2 indicavam que a integração das estruturas e da fauna aguardava as fases correspondentes.
- Finalizações cinematográficas e meta de FPS retiradas do escopo.

## Aplicações das aulas 05, 06, 07, 13 e 21

| Etapa | Implementação | Como conferir |
|---|---|---|
| 1. Trajetória discreta | A nave alienígena da galeria percorre uma reta de Bresenham no plano XZ do Observatório. O erro inteiro seleciona as células e a interpolação liga seus centros. | Acompanhar a nave no Observatório, inclusive na volta. |
| 2. Aparência | O editor da galeria converte RGB, CMYK e HSV, com prévia da tonalidade por coleção e controle alfa do halo. | Abrir Galeria → Personalizar cor, editar canais, concluir e selecionar uma peça. |
| 3. Transformações afins | As fitas do Salão aparecem aos pares por reflexão local em X. A placa do Faroeste aplica cisalhamento horizontal proporcional à altura. | Observar as fitas opostas e a base fixa da placa ao vento. |
| 4. Curva paramétrica | Um bote existente do Salão percorre uma elipse; a tangente orienta o casco e as lanternas acompanham o bote. | Comparar a mudança de rumo nos extremos da elipse. |
