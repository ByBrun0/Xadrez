"""Executa a busca em segundo plano e entrega o lance à interface."""
import logging
from queue import Empty, SimpleQueue
from threading import Event, Thread


class TurnoMaquina:
    def __init__(self):
        self.pedido = None

    def cancelar(self):
        if self.pedido:
            self.pedido[1].set()

    def atualizar(self, partida, lado, dificuldade, pronto):
        chave = (partida, partida.posicao, lado, dificuldade) if pronto else None
        if self.pedido:
            anterior, cancelamento, resposta = self.pedido
            if anterior != chave:
                cancelamento.set()
            try:
                lance = resposta.get_nowait()
            except Empty:
                return None
            self.pedido = None
            if anterior == chave and not cancelamento.is_set():
                legais = partida.lances()
                return lance if lance in legais else next(iter(legais), None)
        if chave is not None:
            cancelamento, resposta = Event(), SimpleQueue()
            self.pedido = (chave, cancelamento, resposta)
            Thread(target=self._buscar, args=(chave[1:], cancelamento, resposta),
                   daemon=True, name="Lance da máquina").start()
        return None

    @staticmethod
    def _buscar(argumentos, cancelamento, resposta):
        lance = None
        try:
            from jogo.adversario import escolher_lance

            lance = escolher_lance(*argumentos, cancelado=cancelamento.is_set)
        except Exception:
            logging.exception("Falha na busca da máquina")
        finally:
            resposta.put(lance)
