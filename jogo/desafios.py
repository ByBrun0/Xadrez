"""Posições de treino e validação de soluções pelas regras dos jogos."""
from dataclasses import dataclass

from damas.partida import Partida as Damas
from damas.regras import Posicao as PosicaoDamas
from xadrez import regras
from xadrez.partida import Partida as Xadrez


@dataclass(frozen=True)
class Desafio:
    nome: str
    objetivo: str
    dica: str
    pedras: tuple
    mate: int = 0
    capturas: int = 0
    criterio: str = ""
    nivel: str = "Inicial"

    def partida(self):
        tabuleiro = ["."] * 64
        for casa, peca in self.pedras:
            tabuleiro[casa] = peca
        if self.capturas:
            return Damas(PosicaoDamas(tuple(tabuleiro)))
        return Xadrez(regras.Posicao(tuple(tabuleiro), roques=frozenset()))


DESAFIOS = {
    "mate1": Desafio("Mate em um", "Dê xeque-mate em um lance.",
                     "Use a dama. O rei branco já cobre as fugas centrais.",
                     ((19, "R"), (47, "D"), (3, "r")), mate=1),
    "mate2": Desafio("Mate em dois", "Force o mate em até dois lances das brancas.",
                     "Procure um primeiro lance que mantenha o rei preto no canto.",
                     ((21, "R"), (29, "D"), (7, "r")), mate=2),
    "cadeia": Desafio("Captura em cadeia", "Capture duas pedras em uma jogada.",
                      "Comece em a1 e procure as duas continuações a partir de c3.",
                      ((0, "P"), (9, "p"), (25, "p"), (27, "p"), (63, "p")), capturas=2),
    "corredor": Desafio("Mate no corredor", "Dê mate na última fileira.",
                        "Os próprios peões do rei preto fecham as fugas.",
                        ((6,"R"),(0,"T"),(62,"r"),(53,"p"),(54,"p"),(55,"p")), mate=1),
    "defesa": Desafio("Defesa em xeque", "Saia do xeque sem permitir mate no próximo lance.",
                      "Antes de escolher a fuga do rei, procure a resposta da dama preta.",
                      ((60,"R"),(43,"r"),(12,"d"),(58,"T")), criterio="defesa", nivel="Intermediário"),
    "promocao": Desafio("Promoção decisiva", "Promova o peão e dê mate no mesmo lance.",
                        "O rei preto está ao alcance do salto de uma peça.",
                        ((26,"R"),(40,"r"),(49,"P"),(33,"T"),(20,"B")), mate=1,
                        criterio="promocao", nivel="Avançado"),
    "defesa_dupla": Desafio("Mate em dois com defesa dupla", "Force mate e deixe pelo menos duas defesas.",
                            "Um passo do rei branco pode cobrir as casas das duas respostas.",
                            ((19,"R"),(4,"r"),(55,"D")), mate=2, criterio="duas_defesas", nivel="Avançado"),
    "para_tras": Desafio("Captura para trás", "Capture três pedras, incluindo um salto para trás.",
                        "Depois de chegar a e5, olhe a diagonal que volta à quarta fileira.",
                        ((0,"P"),(9,"p"),(27,"p"),(29,"p"),(63,"p")), capturas=3,
                        criterio="para_tras", nivel="Intermediário"),
    "maioria": Desafio("Lei da maioria", "Capture o maior número de pedras em uma jogada.",
                       "A pedra em e1 tem uma captura aparente. Procure a rota mais longa.",
                       ((0,"P"),(9,"p"),(27,"p"),(4,"P"),(13,"p"),(63,"p")), capturas=2),
    "longo_alcance": Desafio("Dama de longo alcance", "Capture duas pedras em diagonais diferentes.",
                            "O pouso depois da primeira captura precisa alinhar com a segunda pedra.",
                            ((0,"D"),(9,"p"),(29,"p"),(59,"p"),(63,"p")), capturas=2,
                            criterio="longa", nivel="Avançado"),
    "coroacao": Desafio("Coroação no fim da cadeia", "Capture duas pedras e termine promovida.",
                       "Siga com a pedra de b4 em direção à última fileira.",
                       ((25,"P"),(34,"p"),(52,"p"),(63,"p")), capturas=2,
                       criterio="coroacao", nivel="Intermediário"),
}


def catalogo(damas):
    return tuple(codigo for codigo, desafio in DESAFIOS.items()
                 if bool(desafio.capturas) == damas)


def respostas(posicao):
    return [regras.aplicar(posicao, lance) for lance in regras.legais(posicao)]


def mate(posicao):
    return regras.em_xeque(posicao) and not any(regras.legais(posicao))


class Tentativa:
    def __init__(self, desafio):
        self.desafio = desafio
        self.estado = ""
        self.dica_visivel = False

    @property
    def mensagem(self):
        if self.estado == "Desafio resolvido":
            return "O objetivo foi cumprido. A conclusão foi registrada no álbum."
        return self.desafio.objetivo + " Veja a dica ou tente outra sequência."

    def _captura_valida(self, partida):
        lance = partida.historico[-1]
        if len(lance.capturadas) < self.desafio.capturas:
            return False
        pontos = (lance.origem, *lance.pousos)
        if self.desafio.criterio == "para_tras":
            return any(fim//8 < inicio//8 for inicio,fim in zip(pontos,pontos[1:]))
        if self.desafio.criterio == "coroacao":
            return partida.posicao.tabuleiro[lance.destino] == "D"
        if self.desafio.criterio == "longa":
            diagonais = {(fim//8-inicio//8)*(fim%8-inicio%8) > 0
                         for inicio,fim in zip(pontos,pontos[1:])}
            return len(diagonais) == 2
        return True

    def atualizar(self, sessao):
        partida = sessao.partida
        total = len(partida.historico)
        if self.estado or sessao.bloqueada or total == 0:
            return
        if self.desafio.capturas:
            acertou = self._captura_valida(partida)
        elif self.desafio.criterio == "defesa":
            acertou = not any(mate(posicao) for posicao in respostas(partida.posicao))
        elif mate(partida.posicao):
            acertou = ((self.desafio.criterio != "promocao" or bool(partida.historico[-1].promocao))
                        and (self.desafio.criterio != "duas_defesas" or total == 3))
        elif self.desafio.mate == 2 and total == 1:
            def quantidade_mates(defesa):
                seguinte = regras.aplicar(partida.posicao, defesa)
                return sum(mate(posicao) for posicao in respostas(seguinte))

            defesas = partida.lances()
            minimo = 2 if self.desafio.criterio == "duas_defesas" else 1
            if len(defesas) >= minimo:
                quantidade, defesa = min(((quantidade_mates(lance), lance) for lance in defesas),
                                         key=lambda opcao: opcao[0])
                if quantidade:
                    sessao.executar(defesa)
                    return
            acertou = False
        elif total == 2:
            return
        else:
            acertou = False
        self.estado = "Desafio resolvido" if acertou else "Objetivo não alcançado"
        sessao.limpar()
