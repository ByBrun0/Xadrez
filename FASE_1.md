# Fase 1 — Câmera, escala e qualidade

Esta auditoria cobre os oito ambientes ativos. Floresta e Jungle são o
mesmo cenário. A câmera, a renderização e as proporções são compartilhadas
pelas duas faces do tabuleiro.

## Checklist com evidência

| Item | Resultado | Evidência |
| --- | --- | --- |
| Câmera livre | F9 em Fotografia e Contemplação. Deslocamento WASD, subida com Espaço, descida com Shift esquerdo e rotação de 360°. A inclinação chega perto do zênite e do solo. O movimento usa suavização e volumes de colisão aproximados. | Prancha `camera-livre.jpg` e testes de movimento, colisão e restauração em `testes/test_fase1.py`. |
| Escala | A superfície da mesa corresponde a 0,80 m. A projeção 3D converte o mundo para metros. O tabuleiro, os cliques e as regras mantêm as coordenadas locais existentes. | Pranchas `antes-*.jpg` e `depois-*.jpg`, oito direções de órbita por mapa e teste de equivalência da projeção. |
| Qualidade | Os marcos distantes usam o mesmo posicionamento determinístico em todos os perfis. Alteram-se a malha, o alcance e os efeitos. A distribuição rejeita interseções entre volumes gerados e respeita áreas reservadas. | `deserto-tres-perfis.jpg`, na ordem Baixa, Normal e Alta, e teste das distâncias mínimas dos marcos. |

## Auditoria de escala

As medidas são aproximadas, tomadas da base ao topo dos modelos ou pelo
diâmetro no caso do instrumento armilar. A tabela usa a mesa de 0,80 m
como referência comum.

| Mapa | Referência | Antes | Depois |
| --- | --- | ---: | ---: |
| Praça Diurna | Árvores da praça | 1,7 m | 9,5 m |
| Floresta | Árvores próximas da clareira | 2,6–3,5 m | 30–35 m |
| Faroeste | Fachadas principais | 1,6 m | 4,0 m |
| Deserto | Pirâmide principal | 1,8 m | 12 m |
| Templo das Marés | Farol | 1,6 m | 13 m |
| Salão das Lanternas | Arcos do pavilhão | 1,5 m | 2,7 m |
| Jardim dos Ventos | Árvores das ilhas próximas | 1,6 m | 8 m |
| Observatório | Maior anel armilar, diâmetro | 1,8 m | 2,4 m |

Os primeiros renders revelaram troncos da Praça na linha de visão da mesa e
uma interseção entre a câmera de apresentação e a pirâmide redimensionada.
As árvores foram recuadas e as pirâmides passaram para o horizonte.

## Perfis gráficos

| Ajuste | Baixa | Normal, qualidade média | Alta |
| --- | --- | --- | --- |
| Distância de projeção | 46 m | 62 m | 92 m |
| Sombras | Contato | 3 projeções, até 10 m da mesa | 5 projeções e silhuetas mais subdivididas, até 16 m |
| Atmosfera | Névoa por distância | 1 amostra vertical | 3 amostras verticais |
| Água | Reflexo especular amplo e malha reduzida | Fresnel e reflexo direcional | Reflexo direcional com lóbulo adicional |
| Céu, partículas e vida animada | Menos estrelas, gotas, folhas e partículas | Densidade intermediária | Mais estrelas e detalhes atmosféricos |
| Pós em Fotografia e cinemáticas | Desligado | Brilho e desfoque discretos | Brilho e desfoque mais fortes |

O pós-processamento usa cor e profundidade do framebuffer. Ele acontece
antes da interface e fica fora da partida normal para manter as casas
nítidas. A névoa vertical é uma integração aproximada por altura. As
sombras continuam planares e os reflexos da água usam cores procedurais
do céu e brilho especular.

## Técnicas

- **Aulas 18 e 19.** Perspectiva, matriz de vista e orientação da câmera.
- **Aulas 22 a 24.** Superfícies de revolução, malhas compostas,
  subdivisões por perfil e deformação das copas.
- **Aulas 25 a 27.** Densidade das partículas, projeções planares,
  ondas, normais analíticas e Fresnel.
- **Complementares.** `graficos/escala_mundo.py` converte o espaço
  de renderização para metros. `graficos/distribuicao.py` usa rejeição
  por distância mínima. `graficos/colisao_camera.py` usa cilindros
  conservadores para a navegação. `graficos/pos_processamento.py` usa
  framebuffer com profundidade para brilho e desfoque.

## Evidência e desempenho

Intel UHD Graphics, framebuffer de 1100 × 800, 20 quadros em cada caso.
FPS equivalente calculado a partir da mediana com sincronização da GPU,
sem VSync. As pranchas mostram oito posições ao redor da mesa, duas vistas
do tabuleiro e duas direções de observação.

| Mapa | Antes, Normal | Depois, Normal | Depois, Baixa | Depois, Alta | Pranchas |
| --- | ---: | ---: | ---: | ---: | --- |
| Praça | 96,9 | 114,4 | 138,6 | 100,8 | [Antes](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/antes-dia.jpg) · [Depois](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/depois-dia.jpg) |
| Floresta | 69,1 | 135,5 | 152,6 | 125,3 | [Antes](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/antes-floresta.jpg) · [Depois](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/depois-floresta.jpg) |
| Faroeste | 55,8 | 141,0 | 162,2 | 131,5 | [Antes](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/antes-faroeste.jpg) · [Depois](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/depois-faroeste.jpg) |
| Deserto | 114,9 | 142,0 | 153,7 | 132,4 | [Antes](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/antes-deserto.jpg) · [Depois](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/depois-deserto.jpg) |
| Templo das Marés | 120,8 | 133,0 | 144,9 | 124,4 | [Antes](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/antes-mares.jpg) · [Depois](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/depois-mares.jpg) |
| Salão das Lanternas | 92,4 | 99,2 | 124,1 | 94,5 | [Antes](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/antes-lanternas.jpg) · [Depois](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/depois-lanternas.jpg) |
| Jardim dos Ventos | 101,1 | 123,1 | 143,1 | 110,5 | [Antes](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/antes-ventos.jpg) · [Depois](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/depois-ventos.jpg) |
| Observatório | 32,6 | 98,9 | 125,0 | 95,1 | [Antes](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/antes-orbitas.jpg) · [Depois](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/depois-orbitas.jpg) |

Cinco dos oito mapas alcançaram 120 FPS equivalentes no perfil Normal nesta
medição. Praça, Salão e Observatório ficaram abaixo da meta. O benchmark
avalia a partida em posição inicial. Fotografia e cinemáticas usam outra
passagem de composição e não entram nos números.

[Câmera livre olhando para cima e para baixo](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/camera-livre.jpg) · [Deserto nos três perfis](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/deserto-tres-perfis.jpg) · [Medição antes](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/antes-desempenho.json) · [Medição depois](C:/Users/Bruno/.codex/visualizations/2026/11/03/01a1a23a-df98-7483-bc2d-0f02de678f25/fase1-escala/depois-desempenho.json)

## Limites da fase

Os volumes de navegação cobrem os marcos estruturais e a mesa. Detalhes
menores ainda podem exigir volumes próprios. A remodelagem individual
da fauna e dos cenários e a revisão criativa das finalizações e da intro
pertencem às fases seguintes.
