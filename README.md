# Praça dos Dois Jogos

Xadrez e damas brasileiras para duas pessoas no mesmo computador.
Um tabuleiro reversível sobre uma mesa de pedra, com oito ambientes na galeria.

## Executar

Use Python 3.10 ou posterior e suporte a OpenGL 3.3, como nos exemplos das
aulas 15–17. Na pasta do projeto:

```powershell
python -m pip install -r requirements.txt
python main.py
```

A praça gera texturas próprias para pedra, madeira, piso e bacias na
inicialização. As malhas, as texturas e a interface usam NumPy e Pillow
e são desenhadas com PyOpenGL e GLFW.

A tela inicial mostra prévias renderizadas da praça. Escolha o ambiente,
o oponente, a qualidade e a chuva. Clique em Jogar xadrez ou Jogar damas.
A câmera faz uma aproximação antes de liberar a partida. Esc pula essa
apresentação.

## Contra a máquina

Escolha Máquina no botão Oponente da tela inicial. Você joga com as peças
claras nos dois tabuleiros. A máquina usa as escuras, e a câmera mantém
a perspectiva do jogador humano quando o turno muda.

Casual usa uma busca curta. Estratégica explora mais respostas, incluindo
capturas obrigatórias das damas. Os dois níveis usam minimax com poda
alfa-beta em Python e os motores de regras já usados na dupla local.
A busca roda em segundo plano e descarta respostas de uma posição que
mudou por reinício ou troca de tabuleiro. A estratégia avalia posições
sob um limite de tempo. Os motores da partida decidem os resultados e
empates oficiais do jogo, incluindo os que dependem do histórico.

## Rever lances

Pressione L durante a partida ou escolha Rever lances no painel ou na
tela de resultado. As setas avançam ou recuam um lance. Home mostra a
posição inicial, End mostra a posição atual, e Esc ou L encerra a revisão.
O menu também oferece botões Anterior e Seguinte. A revisão reconstrói
posições e sequências de captura usando o histórico, sem editar a partida.
Os cantos dourados mostram a origem e o destino do lance exibido.

## Jogar e virar o tabuleiro

Clique em uma peça da sua cor e depois em um destino marcado, ou segure
o botão esquerdo e arraste a peça. Um anel verde indica um destino legal
e um anel vermelho indica uma soltura inválida. Soltar fora de uma casa
permitida devolve a peça suavemente. Esc também cancela o arraste.
Nas damas, indique cada pouso de uma captura múltipla. A seleção fica
presa à sequência até completar todos os saltos.

Passar o mouse sobre uma peça mostra seu nome na faixa superior. Destinos
livres têm um ponto dourado e capturas têm um anel alaranjado. Nas damas,
a faixa informa a quantidade obrigatória de capturas e o avanço da sequência.

Arraste uma das alças de bronze da moldura para cima. As peças saltam para
as bacias, o tabuleiro sobe e seu arraste controla a virada. Solte depois
da metade para trocar de jogo, ou antes da metade para voltar. O botão
do painel e a tecla V executam a virada completa.

Cada face guarda posição, turno, resultado, histórico, contadores e oferta
de empate enquanto o programa estiver aberto. Nova partida reinicia
somente o jogo visível, após confirmação.

## Menu e mapas

O menu se recolhe após um segundo sem o mouse sobre ele. Passe o mouse na
aba vertical MENU, na borda direita, para abri-lo. Use **Fixar** para
mantê-lo aberto e **Soltar** para voltar ao recolhimento automático.
Clicar na aba vertical também alterna esse estado.

**Partida** reúne revisão, reinício, abandono e empates. **Praça** reúne
mapa, chuva, qualidade, câmera e contemplação. A virada do tabuleiro e a
ajuda ficam acessíveis nas duas abas. Promoção, ajuda e confirmações
mantêm o menu aberto. O painel desliza sobre a cena, mantendo o
enquadramento e a seleção das casas estáveis durante a abertura.

Uma faixa permanente mostra jogo, turno, xeque, resultado e instruções de
promoção ou captura múltipla, mesmo com o menu recolhido. A mudança de turno
também aparece em um aviso animado breve. A faixa e o menu recebem os cliques
sobre suas áreas, impedindo selecionar peças por trás deles.

O mapa inicial é a Praça Diurna. Use a Galeria da tela inicial ou da aba
Praça para escolher um cenário. Salvamentos da antiga Praça Noturna
abrem na Praça Diurna com as partidas preservadas. A órbita da câmera
permite observar os astros em coordenadas do mundo.

Os bancos usam uma grade subdividida, arredondamento BEVEL e curvatura
BEND adaptados da aula 24. As normais são recalculadas após as deformações.
Essas malhas são preparadas na inicialização e reutilizadas pela GPU.

O modo Contemplar a praça, disponível no painel ou pela tecla C, faz uma
órbita lenta com a partida suspensa. C ou Esc retorna à vista anterior.
No perfil Normal, as copas balançam com BEND, folhas caem perto das árvores
e as lanternas variam de intensidade suavemente.

Os chafarizes usam jatos balísticos com gravidade, reciclagem de partículas
e ondas na água. B alterna a chuva nos dois ambientes. As gotas ficam na
periferia da praça, com luz mais fria e transição de cor para o céu ao
longe. As trajetórias da água e das gotas adaptam a aula 25.

Ao encerrar uma partida, a câmera se aproxima do rei em mate ou da última
peça movimentada. A tela de resultado oferece Revanche, Trocar de jogo e
Continuar observando. A revanche reinicia a face ativa. A outra face
conserva sua partida.

## Qualidade gráfica

Veja o checklist e a [auditoria da Fase 1](FASE_1.md).

**Q** e o botão **Qualidade** percorrem Normal, Baixa e Alta. Normal é o
perfil padrão. Alta acrescenta detalhes distantes e mais segmentos nos
astros e peças. Os parâmetros ficam juntos em `jogo/configuracao.py`.

| Parte | Normal | Baixa |
|---|---|---|
| Segmentos das peças | 32 | 16 |
| Limite das texturas do cenário | 1024 pixels | 512 pixels |
| Copas por árvore | 3 | 1 |
| Segmentos das copas | 24 | 12 |
| Grade de bancos e detalhes do piso | Mais subdivisões | Menos subdivisões |
| Sol e lua | 32 segmentos | 16 segmentos |
| Estrelas | 220 | 64 |
| Luzes locais noturnas | 6, incluindo os dois postes da praça | 4, uma por lanterna da mesa |
| Movimento das copas | BEND animado | Estáticas |
| Folhas em queda | 8 | Desativadas |
| Intensidade das lanternas | Variação suave | Constante |
| Partículas dos chafarizes | 240 | 76 |
| Gotas de chuva, quando ligada | 400 | 128 |
| Sombras no tabuleiro | Silhuetas projetadas com três amostras | Discos de contato em um lote |
| Peça selecionada | Pequena levitação | Elevação fixa |
| Câmera de entrada | 2,2 segundos | 1,2 segundo |

Regras, indicadores de lances, arraste, movimentos das peças e virada
funcionam nos três perfis. Os textos e as coordenadas mantêm sua resolução
para facilitar a leitura. As imagens originais do cenário são liberadas
da memória após preparar as texturas reduzidas. Os recursos dos mapas são
carregados no primeiro uso e permanecem disponíveis até fechar a janela.

## Controles

| Comando | Ação |
|---|---|
| Clique esquerdo | Seleciona peça, destino ou botão do painel |
| Segurar o botão esquerdo sobre uma peça e mover | Arrasta a peça sobre o tabuleiro |
| Arraste uma alça para cima | Controla a virada entre os dois jogos |
| Botão direito e arraste | Orbita a câmera |
| Roda do mouse | Aproxima e afasta |
| V | Vira automaticamente |
| Home | Restaura a câmera para o jogador da vez |
| G | Liga ou desliga o giro automático por turno |
| Q | Percorre os perfis Normal, Baixa e Alta |
| F9 | Abre ou fecha a câmera livre na partida, Contemplação e Fotografia |
| B | Alterna o efeito do mapa: chuva na Praça e na Jungle, areia no Deserto, poeira no Faroeste, ressaca no Templo, folhas no Jardim, lanternas no Salão e meteoros no Observatório |
| O na tela inicial | Alterna Dupla local e Máquina |
| L | Entra ou sai da revisão de lances |
| Setas, Home e End em revisão | Navegam pelo histórico |
| C | Entra ou sai da contemplação quando a partida está livre |
| D, T, B, C | Escolhe a promoção no xadrez |
| E | Oferece ou aceita empate |
| R | Reivindica empate no xadrez, na posição atual ou com o próximo lance indicado |
| X | Solicita abandono |
| N | Solicita nova partida do jogo visível |
| Enter | Confirma abandono ou nova partida |
| Esc | Cancela seleção, promoção, confirmação ou virada manual ainda segurada |
| H | Mostra ou fecha a ajuda |

As partidas ficam bloqueadas durante movimentos e viradas. Uma captura
múltipla iniciada deve ser concluída antes de virar, reiniciar ou abandonar.
A câmera só gira depois da animação completa da jogada. O painel mostra
turno, resultado, ofertas, avisos e contagem de peças capturadas.

## Organização

| Módulo | Responsabilidade |
|---|---|
| `main.py` | Janela, laço principal e ciclo de vida dos recursos |
| `jogo/configuracao.py` | Dimensões, cores, tempos e níveis de qualidade |
| `jogo/sessao.py` | Duas partidas preservadas, seleção e coordenação de animações |
| `jogo/interface.py` | Eventos de mouse, teclado, confirmação e comandos |
| `jogo/interacao.py` | Limiar do arraste, peça suspensa e retorno visual |
| `jogo/apresentacao.py` | Câmera de entrada, contemplação e encerramento |
| `jogo/adversario.py` e `jogo/turno_maquina.py` | Busca de lances e coordenação da resposta em segundo plano |
| `jogo/revisao.py` | Posições e trajetórias reconstruídas pelo histórico |
| `jogo/animacao.py` | Trajetórias de peças, capturas, promoção e virada |
| `xadrez/` | Regras e estado do xadrez |
| `damas/` | Regras e estado das damas brasileiras |
| `graficos/camera.py` | Órbita, zoom, projeção e raio de seleção |
| `graficos/malhas.py` | Primitivas e transformações de malhas |
| `graficos/modificadores.py` | BEVEL e BEND da aula 24 aplicados aos bancos |
| `graficos/mapas.py` | Cores dos ambientes, astros e luzes em coordenadas 3D |
| `graficos/renderizador.py` | Shaders, texturas e buffers na GPU |
| `graficos/sombras.py` | Projeção das silhuetas e sombras de contato |
| `graficos/cena.py` | Composição da cena e recursos compartilhados |
| `graficos/tabuleiro.py` | Duas faces, alças, casas e coordenadas |
| `graficos/pecas.py` | Perfis e detalhes das seis peças de xadrez |
| `graficos/pecas_damas.py` | Pedras, damas e emblemas |
| `graficos/cenario.py` | Mesa, bancos, bacias, árvores, canteiros, postes e céu |
| `graficos/painel.py` | Texto, botões e textura do painel |
| `graficos/informacoes.py` | Faixa permanente e aviso animado de turno |
| `graficos/telas.py` | Prévias ilustradas, escolha inicial e resultado |
| `graficos/efeitos.py` | Folhas em trajetórias paramétricas |
| `graficos/particulas.py` | Chafarizes e chuva, com trajetórias avaliadas pelo shader |
| `graficos/texturas.py` | Texturas procedurais da pedra, madeira, piso e bacias |

A sessão confirma o lance lógico uma vez. As animações usam a posição
anterior e a seguinte. Geometrias repetidas compartilham buffers. A praça é
agrupada por material. As duas qualidades são preparadas na inicialização,
permitindo alternar sem reconstruir a cena durante a partida. Texturas
estáticas usam mipmaps e a textura do painel muda somente com seu conteúdo.

## Salvar e retomar

O jogo grava as duas partidas normais ao fechar a janela ou voltar à tela
inicial com **F2**. O botão **Continuar** recupera a face ativa, o histórico,
o turno, os resultados, o oponente, a dificuldade e as preferências de
ambiente, chuva, qualidade e giro automático. Uma captura múltipla já
iniciada volta com o último pouso e suas continuações legais.

O arquivo fica em `~/.praca-dos-dois-jogos/partidas.json`, na pasta do usuário.
Ao escolher um jogo novo com um salvamento existente, confirme a substituição
na tela inicial. A gravação ocorre na saída normal ou no retorno ao menu.

## Desafios

Na tela inicial, selecione **Desafios** ou pressione **T**. Escolha **Mate em
um**, **Mate em dois** ou **Captura em cadeia**. Você joga com as brancas.
No mate em dois, o jogo verifica se o primeiro lance força mate contra
qualquer defesa legal, então joga uma das defesas que deixam menos
finalizações disponíveis. Em damas, os caminhos alternativos seguem a lei
da maioria.

Use **H** para ver a dica, **N** para tentar novamente e **F2** para voltar ao
catálogo. Os mesmos comandos ficam no painel lateral. As tentativas usam
uma sessão independente e o botão **Continuar** mantém as partidas normais.

## Edição de clube clássico

A abertura dura três segundos na qualidade Normal e um segundo e meio na
Baixa. **Esc** ou **Enter** vai direto para a tela inicial. O menu lateral
mantém a tipografia proporcional à janela. Em janelas baixas, role sobre
o painel para acessar seus comandos.

- **Setas e Enter** movimentam o cursor do tabuleiro, selecionam a peça e
  confirmam o destino. **Esc** cancela uma seleção quando o lance permite.
- **Alto contraste**, na aba **Praça**, amplia as coordenadas e usa formas
  distintas para destinos livres e de captura. A preferência é recuperada
  em **Continuar**.
- **L** abre a revisão. O caderno lateral permite rolar a lista e clicar em
  um lance para ver sua posição. Em janelas baixas, a roda sobre os
  registros percorre a lista e, na área acima, desloca o painel.
- **F12** abre a fotografia durante a partida ou contemplação. Arraste com
  o botão direito para orbitar e use a roda para aproximar. **Enter** grava um
  PNG em `~/.praca-dos-dois-jogos/Capturas`. **Esc** retorna à vista anterior.
- **F9** também abre a câmera livre diretamente na partida. A partida
  pausa enquanto você explora. **WASD** desloca a câmera,
  **Espaço** sobe e **Shift esquerdo** desce. Arraste com o botão direito para
  olhar em qualquer direção. A roda avança ou recua suavemente. **F9** volta à
  órbita e **Home** restaura a vista no jogo.
- Na câmera normal da partida, arraste para cima com o botão direito para
  olhar o céu. O tabuleiro continua selecionável quando estiver visível.
- O catálogo mostra selos das primeiras conclusões e guarda o progresso em
  `~/.praca-dos-dois-jogos/album.json`.

### Medição da água

Medianas em milissegundos por quadro em 1100 × 800 na Intel UHD Graphics.
Cada configuração tem 48 quadros medidos com sincronização da GPU, com
interface oculta e chuva desligada. A referência mantém a malha da água
plana. Variações entre as rodadas podem ser maiores que o custo do efeito.

| Ambiente | Perfil | Água plana | Água animada |
| --- | --- | ---: | ---: |
| Dia | Normal | 16,13 | 16,76 |
| Noite | Normal | 20,03 | 21,19 |
| Dia | Baixa | 14,23 | 14,51 |
| Noite | Baixa | 18,32 | 15,59 |

## Cenários fantásticos

Abra **Galeria de mapas e peças** na tela inicial ou **Galeria** na aba
**Praça**. Selecione um ambiente e use **Aplicar ambiente**. **Ver efeito**
abre o enquadramento de demonstração; **Espaço** alterna a comparação e
**Esc** volta à galeria. O tabuleiro e as duas partidas são preservados.

A segunda página reúne **Floresta · Jungle**, com árvores gigantes, cipós e
samambaias, **Deserto**, com pirâmides escalonadas e um oásis com água da
Aula 27, e **Faroeste**, com fachadas maiores, varandas, carroção e trilhos.
O **Observatório das Órbitas** ganhou nebulosa, planetas com anéis, luas e
cometas. Use o botão de página ou as setas para navegar.

O **Salão das Lanternas Suspensas** tem lanternas de papel distribuídas em
três planos animados, além de arcos e luzes próximas da mesa (Aulas 22,
25 e 26). O **Templo das Marés** agora fica sobre o oceano, com arcos de
pedra, faróis, algas, conchas, espuma e cardumes na superfície (Aulas 23,
26 e 27). No **Jardim dos Ventos**, passarelas ligam ilhas em alturas
diferentes e folhas, flâmulas, sinos e um moinho reagem ao vento (Aulas
20–25). A **Praça Diurna** ganhou mosaicos, floreiras, bancos secundários,
placas ornamentais e bordas novas nos chafarizes (Aulas 22–24).

| Ambiente | Técnica em destaque |
| --- | --- |
| Templo das Marés | Aula 27, `lago.py`. Soma de ondas, normais analíticas, reflexão procedural do céu e Fresnel. As cristas do lago receberam uma faixa de luz própria para serem visíveis no enquadramento de partida. |
| Salão das Lanternas Suspensas | Aula 26, `iluminacao_de_phong.py`, `tipos_de_fontes_luminosas.py` e `sombras.py`. Materiais de pedra e bronze, lanternas pontuais e projeção de sombras. |
| Jardim dos Ventos | Aula 24, `modificadores.py`, e Aula 25, `simulacao_fonte_particulas.py`. BEND nas copas e trajetórias com aceleração vertical e tempo de vida nas folhas. |
| Observatório das Órbitas | Aulas 18–19, câmera e projeção, e Aulas 20–23, transformações e superfícies. Anéis de revolução com matrizes de órbita e satélites. |

As coleções **Madeira Clássica**, **Marfim e Ônix** e **Bronze e Jade**
funcionam nos dois jogos. A galeria mostra as duas cores e o acabamento
de cada coleção. **Continuar** recupera a coleção e o ambiente salvos.

O catálogo de desafios agora tem seis posições de xadrez e cinco de
damas. Ao fim da animação da tentativa, um cartão informa sucesso ou
fracasso. O cartão permite avançar, repetir, consultar a dica no
fracasso ou voltar ao catálogo.

### Desempenho dos cenários

Mediana de 44 quadros por combinação, com a interface e a sincronização
da GPU em 1100 × 800, na Intel UHD Graphics. A meta de 60 FPS corresponde
a 16,67 ms por quadro. Os valores descrevem esta medição local.

| Ambiente | Normal | Baixa |
| --- | ---: | ---: |
| Templo das Marés (remodelado) | 16,12 ms | 10,43 ms |
| Salão das Lanternas Suspensas (remodelado) | 16,25 ms | 13,33 ms |
| Jardim dos Ventos (remodelado) | 15,75 ms | 12,46 ms |
| Praça Diurna (remodelada) | 14,39 ms | 15,04 ms |
| Observatório das Órbitas (remodelado) | 22,00 ms | 16,93 ms |
| Floresta · Jungle (remodelada) | 18,00 ms | 16,92 ms |
| Faroeste (remodelado) | 21,07 ms | 22,77 ms |
| Deserto (remodelado) | 21,00 ms | 16,12 ms |

## A Bússola dos Oito Mundos

O menu inicial oferece **Rever introdução**. A cada inicialização, com a introdução automática ligada, a abertura mostra os oito mapas em 44 segundos. **Esc**, **Enter**
ou **Pular** voltam ao menu. Em **Preferências de cinemática**, é possível
desligar a abertura automática ou seu som. As
preferências ficam em `cinema.json` na mesma pasta das partidas.

| Mapa | Entorno |
| --- | --- |
| Praça Diurna | Copas, telhados, nuvens e aves nos arredores. |
| Floresta | Mais camadas de árvores, um riacho, cogumelos e vaga-lumes. |
| Faroeste | Quarteirões, cânions e um trem em movimento. |
| Deserto | Camadas de dunas, caravana e um obelisco gravado. |
| Templo das Marés | Ilhas, recifes rasos, naufrágio e uma baleia distante. |
| Observatório | Planetas diferentes, asteroides em camadas e luas. |
| Salão das Lanternas | Mais lanternas, pagodes ao longe e um lago com reflexos quentes aproximados. |
| Jardim dos Ventos | Nuvens em níveis distintos, ilhas, cachoeiras e balões. |

Na Galeria, escolha uma coleção e o acabamento do tabuleiro de forma
independente. **Madeira Clássica** usa frisos torneados. **Marfim e Ônix**
usa superfícies facetadas e veios. **Bronze e Jade** combina bases
octogonais, coroas geométricas e medalhões nas damas. Os tabuleiros
**Clássico**, **Marchetaria** e **Esmaltado** têm acabamentos próprios nas
duas faces. A Galeria exibe miniaturas renderizadas com as malhas 3D do jogo.

### Técnicas complementares

- **Instancing e descarte por região.** `graficos/horizontes.py` agrupa
  objetos repetidos em setores. `graficos/renderizador.py` compartilha os
  vértices na GPU e armazena as matrizes das instâncias em outro buffer.
  A direção da câmera permite descartar setores ao desenhar.
- **Água translúcida e brilhos aditivos.** As ondas, normais e reflexos
  seguem a Aula 27. A transparência aproxima a leitura do recife.
  Os halos e partículas de final somam luz usando mistura alfa
  em `graficos/agua.py` e `graficos/efeitos_cinema.py`.
- **Linha do tempo e áudio.** `jogo/cinematica.py` usa câmera e interpolação
  das Aulas 18–21. `jogo/audio_cinema.py` sintetiza WAV com NumPy e reproduz
  assincronamente com `winsound` no Windows. Os clipes visuais continuam
  disponíveis em ambientes sem essa API.

Para reproduzir as medições e montar pranchas, execute
`python -m verificadores.verificar_cinematica pasta-de-saida --quadros 16`. O relatório
JSON inclui mediana, percentil 95 e FPS equivalente por mapa, perfil,
coleção e jogo, além dos trechos da abertura.

### Medição após a revisão

Intel UHD Graphics, 1100 × 800, 16 quadros por caso com sincronização da
GPU. Cada linha resume a mediana das seis combinações de jogo e coleção,
em milissegundos por quadro.

| Mapa | Normal | Baixa | Alta |
| --- | ---: | ---: | ---: |
| Praça Diurna | 11,72 | 9,23 | 12,18 |
| Floresta | 9,03 | 6,95 | 7,25 |
| Faroeste | 8,19 | 7,26 | 7,23 |
| Deserto | 9,57 | 6,87 | 9,36 |
| Templo das Marés | 9,54 | 8,37 | 9,14 |
| Observatório das Órbitas | 11,10 | 8,68 | 13,96 |
| Salão das Lanternas Suspensas | 10,44 | 9,46 | 10,59 |
| Jardim dos Ventos | 12,39 | 8,72 | 11,66 |

As 48 combinações de jogo no perfil Normal ficaram dentro de 16,67 ms
pela mediana. O pior percentil 95 foi 20,83 ms. Os finais do Jardim dos
Ventos e do Observatório tiveram casos acima do orçamento de 60 FPS,
com máximos de mediana de 20,70 ms e 19,16 ms. A reprodução pelos
alto-falantes ainda precisa de conferência manual. A geração dos WAVs e
o controle de encerramento foram verificados em teste.

## Correspondência com as aulas

As implementações abaixo adaptam os conceitos dos exemplos do professor.
O motor de regras continua validando os lances antes de confirmar o estado.

| Melhoria | Base nos arquivos das aulas |
|---|---|
| Pressionar, mover e soltar uma peça | AULA15/cubo_3d_rgb.py, callbacks de mouse |
| Posição do mouse no plano do tabuleiro | AULA18/exemplo_projecao.py e AULA19/camera V2.py, matrizes de câmera e projeção |
| Faixa e textos em texturas | AULA16/exemplo_textura.py e AULA17/cubo_textura.py, texturas e shaders, com o Pillow já usado no projeto |
| Retorno e aviso animado | Aulas 9–14, translação, escala e composição de transformações |
| Base, haste e perfis das peças | AULA22/superficie01.py, superfície de revolução |
| Pescoço do cavalo, mitra do bispo e coroa | AULA22/superficie01.py, amostragem paramétrica e pesos de Bernstein/Bézier |
| Detalhes e bordas arredondadas | Aulas 23–24, faces poligonais e BEVEL |
| Variação sutil do acabamento | AULA15/cubo_3d_rgb.py, cores RGB nos vértices |
| Entrada, contemplação e aproximação no resultado | Aulas 9–14 e 18–19, transformações e câmera |
| Tela inicial e resultado | Aulas 16–17, texturas e shaders, usando o Pillow do projeto |
| Movimento das árvores | AULA24/modificadores.py, BEND, com a fórmula aplicada no shader |
| Folhas e variação das lanternas | Aulas 20–22, animação por tempo e funções paramétricas |
| Perfis Normal e Baixa | AULA24/modificadores.py, OPTIMIZE e redução de subdivisões, e buffers das aulas 15–17 |
| Chafarizes e chuva | AULA25/simulacao_fonte_particulas.py e AULA25/simulacao_chuva.py, gravidade, vida útil e mistura alfa |
| Pedra fosca, madeira acetinada e bronze polido | AULA26/iluminacao_de_phong.py e AULA26/comparando_materiais.py, resposta especular e concentração do brilho no shader |
| Sol e lanternas | AULA26/tipos_de_fontes_luminosas.py, luz direcional e luzes pontuais com atenuação |
| Sombras das peças | AULA26/sombras.py, projeção planar e mistura alfa |
| Água dos chafarizes | AULA27/lago.py, soma de ondas, normais analíticas, reflexo do céu, Fresnel e brilho especular |
| Atmosfera e prévias renderizadas | Aulas 15–19, shaders, texturas e projeção da cena |

As sombras seguem as peças no arraste, no salto e na captura, com recorte na
área das 64 casas. O perfil Normal usa silhuetas simplificadas e uma projeção
encurtada na direção do sol ou da lanterna mais próxima. Durante a virada, as
sombras ficam suspensas até o tabuleiro voltar à mesa.

O oponente usa os motores do projeto e a biblioteca padrão do Python.

As geometrias são geradas uma vez para cada qualidade e armazenadas nos
buffers apresentados nas aulas 15–17. A faixa fixa só atualiza sua textura
quando o texto ou a largura muda. O arraste reutiliza as malhas existentes.

## Damas brasileiras

Peões avançam uma diagonal e capturam nas quatro diagonais. Damas
percorrem diagonais. A captura é obrigatória e vale a lei da maioria.
Vítimas permanecem como obstáculos durante uma sequência e são retiradas
ao fim. A promoção depende da casa final.

| Condição | Tratamento no jogo |
|---|---|
| Adversário sem peças ou movimentos | Vitória |
| Mesma posição e turno pela terceira vez | Empate automático |
| 20 lances de cada lado só com damas, sem captura ou movimento de peão | Empate automático |
| Dama contra dama, duas damas contra dama, ou dama e peão contra dama | Contagem de 5 lances de cada lado |
| Três peças, incluindo dama, contra dama na grande diagonal | Contagem de 5 lances de cada lado enquanto esse final se mantém |
| Acordo | Oferta a partir de 20 lances de cada lado, aceita pelo adversário |
| Abandono | Vitória do adversário |

As contagens de finais começam quando a configuração surge. A derrota por
bloqueio ou eliminação tem prioridade sobre o empate. A interface executa
as contagens automaticamente. Uma nova oferta só pode partir do mesmo lado
depois que o outro também tiver oferecido.

Referências das regras de damas:
[FPD, regras brasileiras](https://www.fpdamas.pt/wp-content/uploads/2025/04/3Regras-das-damas-brasileiras.pdf)
e [texto de competição autorizado pela confederação, artigos 97–104](https://damasciencias.com.br/regras-competicao.html).

## Verificação

```powershell
python -B -m testes.test_xadrez
python -B -m testes.test_damas
python -B -m testes.test_interface
python -B -m testes.test_ambientes
python -B -m testes.test_arraste
python -B -m testes.test_apresentacao
python -B -m testes.test_adversario
python -B -m testes.test_modo_maquina
```

Os dois primeiros testes verificam regras e sessão. O terceiro abre uma
janela oculta e exercita os callbacks de mouse/teclado, projeção das 64 casas,
redimensionamento, mate, uma partida completa de damas, painel, reinício,
arraste das alças e promoção.
O quarto verifica o menu retrátil, estabilidade da projeção, troca de
mapas, posição mundial do sol e modificadores da aula 24.
O quinto verifica arraste, solturas inválidas, cancelamento, perda de foco,
promoção, captura múltipla, faixa fixa e integridade dos modelos.
O sexto passa pela entrada usada por main.py, introdução, contemplação,
resultado, revanche, preservação da outra face, identificação de peças e
trocas de qualidade e mapa. Também verifica a reutilização dos recursos
da GPU durante essas trocas.

Os dois testes adicionais verificam lances legais da máquina, mate,
captura obrigatória, cancelamento, a resposta em ambos os jogos, revisão,
reinício e partículas em Dia e Noite nos dois níveis gráficos.

Para reproduzir as medições e gerar imagens das faces, virada, menu e mapas:

```powershell
python -B -m verificadores.verificar_visual
```

Os resultados ficam em `validacao/`. A medição usa janela oculta em 1100×800,
sincronização vertical desativada e espera pelo término do desenho na GPU.
O indicador no painel é medido com o jogo em execução e inclui a espera
pela sincronização da tela. Esses dois números podem diferir.

## Limites conhecidos

No xadrez, a busca de posição morta é limitada a 20 mil posições e recebe
um orçamento de tempo entre etapas. Uma etapa indivisível pode ultrapassar
esse orçamento. Se a busca ficar inconclusiva, a partida segue. O abandono
ainda concede vitória ao adversário sem verificar se somente ele possui
alguma sequência possível de mate.

As partidas são preservadas durante a execução. Fechar o programa encerra
a sessão.

A validação visual foi feita com imagens renderizadas pelo jogo e os
comandos foram exercitados pelos callbacks. A checagem manual pelo controle
do computador ficou pendente porque a ferramenta retornou imagens de outro
aplicativo ao capturar a janela do jogo.

## Organização do código

Execute os comandos a partir da raiz. O ponto de entrada é `python main.py`.

| Pasta | Conteúdo |
|---|---|
| `jogo/` | Sessão, interação, menus, animações, persistência e adversário |
| `xadrez/` e `damas/` | Regras das duas faces |
| `graficos/` | Câmera, modelos, cenas e renderização |
| `galerias/` | Visualizadores independentes, por exemplo `python -m galerias.galeria_fauna` |
| `testes/` | Testes executáveis, por exemplo `python -B -m testes.test_xadrez` |
| `verificadores/` | Capturas e medições, por exemplo `python -B -m verificadores.verificar_visual` |

## Apresentar o trabalho

No menu inicial, **Apresentar o trabalho** abre treze cenas interativas em uma sessão temporária.
As setas percorrem os slides, Espaço executa a ação principal, Enter aciona o controle complementar,
R reinicia a cena e Esc retorna ao menu. Os botões inferiores também funcionam com o mouse.
Na conclusão, as teclas de 1 a 9 reabrem a demonstração correspondente.

O roteiro parte da mesa reversível e do lance e2–e4. No cavalo, é possível destacar um triângulo,
abrir a malha e acompanhar o traçado da curva de Bézier. No peão, o perfil gera anéis e uma
superfície de revolução. As cenas seguintes demonstram escala, projeção perspectiva e ortográfica,
edição de cores, direção da sombra e brilho do material. O percurso termina com as partículas
do chafariz, as ondas do oceano e o voo da nave pela reta de Bresenham. Nas cenas do peão e do cavalo,
arraste a peça entre as casas indicadas. As preferências e os lances do tour duram apenas a demonstração.
