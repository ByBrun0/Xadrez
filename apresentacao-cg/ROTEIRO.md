# Roteiro de apresentação — Praça dos Dois Jogos

**Bruno Prado dos Santos e Lucas Cerqueira Portela**

**Duração sugerida:** 8 a 10 minutos

Quem fala controla o jogo. Bruno abre e apresenta os slides 1 a 4. Lucas assume do 5 ao 9. Bruno volta para o chafariz e o oceano, Lucas mostra a nave e os dois encerram. As indicações em *itálico* descrevem as ações na tela.

## 1 · Uma mesa, dois jogos e oito mundos — Bruno

*Abra **Apresentar o trabalho** e deixe a câmera percorrer o cenário.*

“Bom dia, pessoal. Eu sou o Bruno e este é o Lucas. Nosso projeto se chama Praça dos Dois Jogos. Ele começou com uma ideia: e se, ao virar uma mesa de xadrez, a gente encontrasse do outro lado uma partida de damas que também pudesse continuar jogando? A partir dessa mesa, criamos oito ambientes para explorar Computação Gráfica. Hoje vamos mostrar como as peças ganham forma, como a câmera e a luz mudam o que vemos e como os cenários ganham movimento.”

## 2 · Uma jogada, duas partidas — Bruno

*Arraste o peão de e2 a e4. Vire a mesa, espere o giro terminar e volte ao xadrez.*

“Guardem a posição deste peão. Ele saiu de e2 e chegou a e4, com o mesmo tamanho e a mesma orientação. Essa mudança de posição é a translação. Agora observem a borda da mesa. Durante a rotação, as casas descrevem arcos em torno de um eixo, e a face das damas aparece. Quando voltamos ao xadrez, o peão continua em e4. Cada face guarda sua própria partida.”

## 3 · Como construímos o cavalo — Bruno

*Mostre o cavalo inteiro, destaque o triângulo, abra a malha e espere o traçado da curva terminar.*

“Estes três vértices delimitam uma face triangular. Quando abrimos a malha, dá para ver como a repetição dessa primitiva constrói a silhueta. Agora acompanhem o traço dourado no pescoço. Usamos quatro pontos de controle para definir uma curva de Bézier. Ela orienta a forma do pescoço, e os triângulos dão superfície a essa forma.”

## 4 · Do perfil à superfície — Bruno

*Mostre o perfil, gere os anéis, pare na faixa entre dois anéis e feche a superfície.*

“O corpo do peão tem simetria em torno do eixo vertical. Este perfil define a largura da peça em cada altura. Quando o perfil gira, cada ponto descreve um anel. Nesta faixa dourada, os triângulos ligam dois anéis vizinhos. Repetindo essa ligação, obtemos a superfície de revolução. O Lucas vai mostrar agora o que determina o tamanho com que os objetos aparecem na tela.”

## 5 · Escala da árvore — Lucas

*Amplie a árvore e restaure a escala. Use a mesa como referência.*

“Olhem a altura da copa em relação à mesa. Vou ampliar a árvore com a câmera parada. A escala passa de 1 para aproximadamente 1,67 vez o tamanho inicial. No próximo exemplo, vamos manter o tamanho dos objetos e mudar a projeção.”

## 6 · Como a projeção muda a imagem? — Lucas

*Mostre os dois peões em perspectiva, alterne para ortográfica e volte uma vez.*

“Qual destes peões parece maior? Os dois têm o mesmo tamanho no jogo. Em perspectiva, o que está mais perto da câmera ocupa uma parte maior da imagem. Vou trocar para a projeção ortográfica. Um peão continua mais ao fundo do tabuleiro, mas agora os dois aparecem com a mesma altura.”

## 7 · A cor da peça — Lucas

*Escolha duas cores na roda. Na segunda, reduza o valor e, por último, ajuste o alfa do halo.*

“Vou escolher azul para a peça e depois passar para o laranja. Essa escolha muda o matiz. Agora vou baixar o valor: o laranja escurece. O painel mostra a cor em RGB, HSV e CMYK. Quando ajusto o alfa, observem a transparência do aro na base.”

## 8 · Luz, material e sombra — Lucas

*Aponte uma casa atingida pela sombra. Mova a luz e aponte onde a sombra cai agora.*

“Guardem esta casa onde a sombra cai. A seta indica a direção da luz. Quando eu mudo essa direção, a região iluminada do peão muda e a sombra passa a ocupar outra parte do tabuleiro. A posição da peça serve de referência para perceber o deslocamento da sombra.”

## 9 · Onde aparece o brilho? — Lucas

*Aponte o reflexo no peão polido e troque os acabamentos.*

“Os dois peões têm a mesma forma e a mesma cor. Procurem a pequena região mais clara no peão polido. Quando troco os acabamentos de lado, o brilho acompanha o acabamento. Esse é o componente especular. Ajustamos sua intensidade e sua concentração para mudar a aparência do material. Agora o Bruno vai mostrar duas maneiras de representar água em movimento.”

## 10 · Uma gota do chafariz — Bruno

*Ative a câmera lenta. Acompanhe a gota dourada, pause perto do ponto mais alto e avance um passo.*

“Vamos seguir a gota dourada. Ela sai do jato, ganha altura e começa a cair. Vou pausar e avançar um passo para vocês acompanharem a trajetória. Muitas outras gotas percorrem esse ciclo em momentos diferentes. É o sistema de partículas que dá ao chafariz a aparência de fluxo contínuo.”

## 11 · Da gota à onda — Bruno

*Mostre por alguns segundos o mar calmo. Ative a ressaca e espere as cristas passarem.*

“No oceano, animamos a superfície para mostrar as cristas das ondas. Quando ativo a ressaca, as cristas ficam mais altas e passam mais depressa. A inclinação da superfície muda ao longo da onda e altera o reflexo que vemos. Para fechar, o Lucas vai mostrar como aplicamos um algoritmo de desenho ao movimento da nave.”

## 12 · Como a nave escolhe o caminho — Lucas

*Mostre a reta e a grade, avance três ou quatro células manualmente e reproduza o voo.*

“Aplicamos o algoritmo de Bresenham à rota da nave. A rota ideal é reta, e as posições disponíveis estão numa grade. O algoritmo acumula o erro da aproximação e decide quando avançar também para a linha vizinha. As células douradas mostram o resultado. Durante o voo, dá para relacionar a trajetória da nave com as células que acabamos de percorrer.”

## 13 · Encerramento — Bruno e Lucas

*Deixe a mesa visível e mantenha o jogo aberto para perguntas.*

**Bruno** — “Começamos com um peão indo de e2 a e4. Abrimos uma peça para ver seus triângulos, construímos outra a partir de um perfil e mostramos como câmera, cor e luz alteram o que o jogador percebe.”

**Lucas** — “Cada técnica resolveu uma questão do jogo. O chafariz precisava de gotas, o oceano precisava de ondas e a nave precisava de uma rota na grade. Obrigado, pessoal. Se quiserem rever alguma demonstração, podemos voltar a ela agora.”
