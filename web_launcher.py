"""Portal de execução: empacota fonte original e backend em um iframe local."""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SIMULADORES = {
    'projetil': ('ado_1/projectile.py', False, 900, 700),
    'atrito': ('ado_2/friction_force.py', True, 1300, 750),
    'centripeta': ('ado_2/centripetal_force.py', True, 1300, 750),
    'arrasto': ('ado_2/drag_force.py', True, 1300, 750),
    'colisoes': ('ado_3/main.py', True, 1300, 800),
}


def _b64(path):
    return base64.b64encode(path.read_bytes()).decode('ascii')


def render_html(simulador):
    arquivo, has_main, _, _ = SIMULADORES[simulador]
    payload = dict(filename=Path(arquivo).name, has_main=has_main,
                   source=_b64(ROOT / 'simuladores' / arquivo),
                   backend=_b64(ROOT / 'web/browser_backend.py'),
                   bootstrap=_b64(ROOT / 'web/bootstrap.py'))
    return (ROOT / 'web/player.html').read_text(encoding='utf-8').replace('__PAYLOAD__', json.dumps(payload))


def mostrar(simulador):
    import streamlit as st
    from streamlit.components.v1 import html
    _, _, w, h = SIMULADORES[simulador]
    st.caption('Para melhor visualização, utilize um computador e mantenha o navegador em tela ampla.')
    # A altura cobre a figura original e a barra de ferramentas; scroll em telas pequenas.
    html(render_html(simulador), height=h + 130, scrolling=True)
