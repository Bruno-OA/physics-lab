"""Testes locais do adaptador com Matplotlib real e eventos de mouse simulados.
Executar: python -m unittest discover -s tests -v
"""
import asyncio
import base64
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'web'))
import browser_backend as backend
from bootstrap import start
from web_launcher import SIMULADORES, render_html
import matplotlib.pyplot as plt


class Output:
    def __init__(self):
        self.frames = 0
        self.errors = []
        self.last = None
    def paint(self, w, h, data):
        assert len(data) == w * h * 4
        self.frames += 1
        self.last = hashlib.sha256(data).hexdigest()
    def error(self, message):
        self.errors.append(message)


def click(ax, x=.5, y=.5):
    px, py = ax.transAxes.transform((x, y))
    backend.dispatch('button_press_event', px, py, 1)
    backend.dispatch('button_release_event', px, py, 1)


def radio_click(radio, index):
    label = radio.labels[index]
    px, py = label.get_transform().transform(label.get_position())
    backend.dispatch('button_press_event', px + 3, py, 1)
    backend.dispatch('button_release_event', px + 3, py, 1)


class Tests(unittest.IsolatedAsyncioTestCase):
    async def load(self, key):
        rel, has_main, _, _ = SIMULADORES[key]
        self.output = Output()
        self.module, self.ui = start((ROOT/'simuladores'/rel).read_text(encoding='utf-8'), rel, has_main, self.output)
        await asyncio.sleep(.02)
        self.assertGreater(self.output.frames, 0)
        return self.module, self.ui

    async def asyncTearDown(self):
        if getattr(self, 'ui', None) is not None and hasattr(self.ui, 'anim'):
            if self.ui.anim.event_source is not None:
                self.ui.anim.event_source.stop()
        if getattr(self, 'module', None) and hasattr(self.module, '_animacao_atual'):
            anim = self.module._animacao_atual[0]
            if anim is not None and anim.event_source is not None:
                anim.event_source.stop()
        plt.close('all')
        await asyncio.sleep(.02)
        if hasattr(self, 'output'):
            self.assertEqual(self.output.errors, [])

    async def test_ado1(self):
        m, _ = await self.load('projetil')
        click(m.slider_v0.ax, .70)
        self.assertGreater(m.slider_v0.val, 90)
        radio_click(m.radio_planetas, 0)
        self.assertEqual(m.radio_planetas.value_selected, m.OPCOES_GRAVIDADE[0])
        self.assertAlmostEqual(m.slider_g.val, m.PLANETAS[m.OPCOES_GRAVIDADE[0]])
        click(m.check_sobrepor.ax, .08, .5)
        # Native checkbox and radio events are delivered by the same adapter.
        if not m.check_sobrepor.get_status()[0]:
            label=m.check_sobrepor.labels[0]
            x,y=label.get_transform().transform(label.get_position())
            backend.dispatch('button_press_event',x+3,y,1)
        self.assertTrue(m.check_sobrepor.get_status()[0])
        click(m.botao_lancar.ax)
        await asyncio.sleep(.25)
        self.assertTrue(len(m.ponto_animado.get_xdata()) > 0)
        self.assertEqual(len(m._curvas_anteriores),1)
        click(m.botao_limpar.ax)
        self.assertEqual(len(m._curvas_anteriores),0)
        t,h,r=m.calcular_resultados(40,45,0,9.81)
        self.assertAlmostEqual(r,1600/9.81)

    async def force(self,key,slider,timekey):
        m,u=await self.load(key)
        click(u[slider].ax,.75)
        self.assertGreater(u[slider].val, u[slider].valmin)
        before=u['estado'][timekey]
        click(u['btn_play'].ax)
        self.assertTrue(u['estado']['rodando'])
        await asyncio.sleep(.25)
        self.assertGreater(u['estado'][timekey],before)
        click(u['btn_play'].ax)
        self.assertFalse(u['estado']['rodando'])
        click(u['btn_reset'].ax)
        self.assertEqual(u['estado'][timekey],0)
        return m,u

    async def test_ado2_atrito(self):
        await self.force('atrito','s_m1','idx')

    async def test_ado2_centripeta(self):
        await self.force('centripeta','s_v','tempo_atual')

    async def test_ado2_arrasto(self):
        m,u=await self.force('arrasto','s_coef','tempo_atual')
        radio_click(u['radio'],1)
        self.assertEqual(u['estado']['modo'],m.MODO_QUADRATICO)

    async def test_ado3(self):
        m,u=await self.load('colisoes')
        await asyncio.sleep(.20)
        self.assertGreater(u.t,0)
        click(u.b_pausa.ax)
        self.assertTrue(u.pausado)
        t=u.t
        await asyncio.sleep(.09)
        self.assertEqual(u.t,t)
        radio_click(u.radio,2)
        self.assertEqual(u.radio.value_selected,m.NOME_CASO3)
        self.assertAlmostEqual(u.res['p_antes'],u.res['p_depois'])
        self.assertAlmostEqual(u.res['K_antes'],u.res['K_depois'])
        click(u.s_m1.ax,.65)
        self.assertAlmostEqual(u.t,0)
        click(u.b_reinicia.ax)
        self.assertEqual(u.t,0)
        click(u.b_pausa.ax)
        self.assertFalse(u.pausado)

    async def test_html_integridade(self):
        for key,(rel,_,_,_) in SIMULADORES.items():
            html=render_html(key)
            payload=json.loads(re.search(r'const config = (.*);',html).group(1))
            self.assertEqual(base64.b64decode(payload['source']),(ROOT/'simuladores'/rel).read_bytes())
            self.assertNotIn('__PAYLOAD__',html)
            self.assertIn('v0.27.7',html)

if __name__=='__main__':
    unittest.main()
