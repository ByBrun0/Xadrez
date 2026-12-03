"""Salvamento local versionado das duas partidas normais."""
import json
from dataclasses import asdict
from pathlib import Path

from jogo.sessao import Sessao
from xadrez.regras import Lance as LanceXadrez
from damas.regras import Lance as LanceDamas
from graficos.mapas import MAPAS
from graficos.colecoes import COLECOES
from graficos.tabuleiro import ACABAMENTOS


ARQUIVO = Path.home() / ".praca-dos-dois-jogos" / "partidas.json"
PREFERENCIAS = {
    "mapa": tuple(MAPAS),
    "colecao": tuple(COLECOES),
    "acabamento": tuple(ACABAMENTOS),
    "qualidade": ("normal", "baixa", "alta"),
    "chuva": (False, True),
    "giro_automatico": (False, True),
    "modo_oponente": ("dupla", "maquina"),
    "dificuldade": ("casual", "estrategica"),
    "alto_contraste": (False, True),
}
PADROES_COMPATIVEIS = {"alto_contraste": False, "colecao": "madeira", "acabamento":"classico"}


def registrar(interface):
    sessao = interface.sessao
    return {
        "versao": 1,
        "lado": sessao.lado,
        "preferencias": {nome: getattr(interface, nome) for nome in PREFERENCIAS},
        "partidas": [
            {"lances": [asdict(lance) for lance in partida.historico],
             "resultado": partida.resultado, "oferta": partida.oferta,
             "ultima_oferta": getattr(partida, "ultima_oferta", None),
             "mapa_final": getattr(partida,"mapa_final",None)}
            for partida in sessao.partidas
        ],
        "captura_parcial": [sessao.selecao, *sessao.passos] if sessao.passos else [],
    }


def gravar(arquivo, dados):
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    temporario = arquivo.with_suffix(".tmp")
    temporario.write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
    temporario.replace(arquivo)


def carregar(arquivo):
    dados = json.loads(arquivo.read_text(encoding="utf-8"))
    sessao = Sessao()
    if dados["versao"] != 1 or dados["lado"] not in (0, 1) or len(dados["partidas"]) != 2:
        raise ValueError("Formato de salvamento incompatível.")
    sessao.lado = int(dados["lado"])
    preferencias = dados["preferencias"]
    if preferencias.get("mapa") == "noite":
        preferencias["mapa"] = "dia"
    for nome, permitidos in PREFERENCIAS.items():
        if nome in PADROES_COMPATIVEIS:
            valor = preferencias.setdefault(nome, PADROES_COMPATIVEIS[nome])
        else:
            valor = preferencias[nome]
        if type(valor) is not type(permitidos[0]) or valor not in permitidos:
            raise ValueError("Preferência inválida no salvamento.")
    for indice, (partida, registro) in enumerate(zip(sessao.partidas, dados["partidas"])):
        for item in registro["lances"]:
            if indice:
                lance = LanceDamas(item["origem"], tuple(item["pousos"]), tuple(item["capturadas"]))
            else:
                lance = LanceXadrez(**item)
            if not partida.jogar(lance):
                raise ValueError("Lance inválido no histórico salvo.")
        resultado = registro["resultado"]
        if not isinstance(resultado, str) or (partida.resultado and partida.resultado != resultado):
            raise ValueError("Resultado inválido no salvamento.")
        partida.resultado = resultado
        mapa_final = registro.get("mapa_final")
        if resultado and isinstance(mapa_final,str) and mapa_final in MAPAS:
            partida.mapa_final = mapa_final
        partida.oferta = registro["oferta"]
        if indice:
            partida.ultima_oferta = registro["ultima_oferta"]
    parcial = dados["captura_parcial"]
    if parcial:
        origem, *pousos = parcial
        passos = tuple(pousos)
        if sessao.lado != 1 or not passos or not isinstance(origem, int) or not 0 <= origem < 64:
            raise ValueError("Captura parcial inválida.")
        opcoes = [lance for lance in sessao.partida.lances(origem)
                  if len(lance.pousos) > len(passos) and lance.pousos[:len(passos)] == passos]
        if not opcoes:
            raise ValueError("Continuação de captura inválida.")
        sessao.selecao, sessao.passos, sessao.opcoes = origem, passos, opcoes
    return sessao, preferencias


def carregar_album(arquivo, identificadores):
    try:
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        return {codigo for codigo in identificadores if codigo in dados} if isinstance(dados, list) else set()
    except (OSError, ValueError, TypeError):
        return set()
