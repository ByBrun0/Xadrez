"""Invariantes dos pivôs e das alturas compartilhadas pelo jogo e pela galeria."""
import unittest

import numpy as np

from graficos.bosque import plantio
from graficos.escala_mundo import METROS_POR_UNIDADE, TREE_SCALE
from graficos.vegetacao import ARVORES, criar_modelo


class VegetacaoTest(unittest.TestCase):
    def test_vertices_e_insercao(self):
        for nome in ARVORES:
            for lod in (False,True):
                with self.subTest(nome=nome,lod=lod):
                    v = criar_modelo(nome,3,lod).vertices
                    self.assertTrue(np.isfinite(v).all())
                    np.testing.assert_allclose([v[:,1].min(),v[:,1].max()],[0,1],atol=1e-6)
                    peciolos = v[v[:,6]==1]
                    self.assertGreater(len(peciolos),0)
                    np.testing.assert_allclose(peciolos[:,:3],peciolos[:,11:14],atol=1e-6)
                    folha = v[v[:,6]>=1]
                    self.assertGreater(np.max(np.abs(folha[:,:3]-folha[:,11:14])),.05)

    def test_plantio(self):
        for mapa in TREE_SCALE:
            itens = list(plantio(mapa))
            self.assertTrue(itens)
            for _,_,_,m in itens:
                altura = m[1,1]*METROS_POR_UNIDADE
                self.assertGreaterEqual(altura,.88*TREE_SCALE[mapa]-1e-6)
                self.assertLessEqual(altura,TREE_SCALE[mapa]+1e-6)


if __name__=="__main__":
    unittest.main()
