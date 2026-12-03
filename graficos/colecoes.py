"""Paletas de peças compartilhadas pelo renderizador e pela galeria."""
from jogo.configuracao import BRONZE, CORES_PECAS
from .materiais import MADEIRA, BRONZE_POLIDO

COLECOES = {
    "madeira": ("Madeira Clássica", CORES_PECAS, BRONZE, MADEIRA),
    "marfim": ("Marfim e Ônix", ((.98,.94,.79),(.15,.18,.24)), (.69,.73,.81),
               (.39, 40, (.9,.92,1.))),
    "jade": ("Bronze e Jade", ((.93,.65,.26),(.08,.35,.25)), (.95,.65,.33),
             BRONZE_POLIDO),
}
