import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Rectangle
from matplotlib.widgets import Slider, Button, RadioButtons

# ---------------------------------------------------------------------------
# CASOS: cada entrada vira uma opcao no menu (RadioButtons).
# Ao clicar em um caso, os sliders recebem os valores abaixo (ver _ao_escolher_caso).
# m = massa (kg), v = velocidade inicial (m/s). O alvo comeca parado (v2 = 0).
# ---------------------------------------------------------------------------
CASOS = {
    "Caso 1: massas iguais": {"m1": 1.0, "m2": 1.0, "v1": 4.0, "v2": 0.0},
    "Caso 2: projetil leve, alvo pesado": {"m1": 1.0, "m2": 4.0, "v1": 5.0, "v2": 0.0},
    "Caso 3: projetil pesado, alvo leve": {"m1": 4.0, "m2": 1.0, "v1": 5.0, "v2": 0.0},
}

# Parametros da cena (posicoes iniciais dos CENTROS dos blocos, em metros)
X1_0 = -8.0
X2_0 = 2.0
DT_QUADRO = 0.03  # passo de tempo simulado por quadro (s)
T_APOS_CHOQUE = 3.0  # tempo simulado exibido depois do choque (s)
# >>> PARTE 3: so o Caso 3 usa estas constantes. Como o bloco 2 sai a 8 m/s,
# parar 3 s depois do choque o levaria para fora da janela (x = 26 m). Entao, no
# Caso 3, a animacao termina quando o CENTRO do bloco 2 chega em X_PARADA_CASO3.
# Os Casos 1 e 2 continuam parando T_APOS_CHOQUE segundos depois do choque.
NOME_CASO3 = "Caso 3: projetil pesado, alvo leve"  # deve ser igual a chave em CASOS
X_PARADA_CASO3 = 15.0  # posicao (m) onde a animacao do Caso 3 termina


# ===========================================================================
# FISICA (somente formulas fechadas, sem integracao numerica)
# ===========================================================================
def momento_linear(m1, m2, v1, v2):
    """Momento linear total p = m1*v1 + m2*v2  (kg.m/s)."""
    return m1 * v1 + m2 * v2


def cinetica_bloco(m, v):
    """Energia cinetica de um bloco K = m*v^2/2  (J)."""
    return 0.5 * m * v**2


def cinetica(m1, m2, v1, v2):
    """Energia cinetica total K = m1*v1^2/2 + m2*v2^2/2  (J)."""
    return cinetica_bloco(m1, v1) + cinetica_bloco(m2, v2)


def colisao_elastica(m1, m2, v1, v2):
    """Velocidades finais (u1, u2) de uma colisao elastica frontal."""
    # Estas duas formulas vem da conservacao simultanea de p e K.
    # No Caso 3 (m1=4, m2=1, v1=5, v2=0):
    #   u1 = (4-1)*5 / 5     = 3 m/s  -> m1 > m2, entao (m1 - m2) > 0: u1 tem o MESMO sinal de v1
    #   u2 = 2*4*5 / 5       = 8 m/s  -> o alvo leve ganha velocidade maior que a do projetil
    u1 = ((m1 - m2) * v1 + 2 * m2 * v2) / (m1 + m2)
    u2 = ((m2 - m1) * v2 + 2 * m1 * v1) / (m1 + m2)
    return u1, u2


def impulso(m, v, u):
    """Teorema do impulso-momento: J = m*(u - v)  (N.s)."""
    # J = variacao do momento do proprio bloco. Caso 3: J1 = 4*(3-5) = -8 ; J2 = 1*(8-0) = +8
    return m * (u - v)


def forca_media(J, dt):
    """Forca media durante o contato: Fmed = |J| / dt  (N), dt em segundos."""
    return abs(J) / dt


def meia_largura(m):
    """Meia-largura visual do bloco (m): cresce com a massa."""
    # So afeta o DESENHO (bloco mais pesado = retangulo maior), nao a fisica das velocidades.
    # Mas influencia o instante da colisao, pois o choque ocorre quando as bordas se tocam.
    return 0.4 + 0.25 * np.sqrt(m)


def instante_colisao(v1, v2, h1, h2):
    """Instante tc em que a distancia entre os centros iguala h1 + h2.
    Retorna None se nao houver colisao (v1 <= v2)."""
    # Distancia entre as BORDAS no instante 0 = (X2_0 - X1_0) - (h1 + h2).
    # Velocidade de aproximacao = v1 - v2. Logo tc = distancia / velocidade (MRU).
    # Caso 3: h1 = 0.9, h2 = 0.65 -> tc = (10 - 1.55)/5 = 1.69 s
    if v1 <= v2:
        return None
    return (X2_0 - X1_0 - (h1 + h2)) / (v1 - v2)


def calcular(m1, m2, v1, v2, dt_ms):
    """Reune todos os resultados fisicos da situacao atual em um dicionario."""
    h1, h2 = meia_largura(m1), meia_largura(m2)
    tc = instante_colisao(v1, v2, h1, h2)
    colide = tc is not None

    if colide:
        u1, u2 = colisao_elastica(m1, m2, v1, v2)
    else:  # R5: sem colisao, as velocidades nao mudam
        u1, u2 = v1, v2

    J1 = impulso(m1, v1, u1)
    J2 = impulso(m2, v2, u2)
    K_antes = cinetica(m1, m2, v1, v2)
    K_depois = cinetica(m1, m2, u1, u2)
    return {
        "colide": colide,
        "tc": tc,
        "h1": h1,
        "h2": h2,
        "v1": v1,
        "v2": v2,
        "u1": u1,
        "u2": u2,
        "p_antes": momento_linear(m1, m2, v1, v2),
        "p_depois": momento_linear(m1, m2, u1, u2),
        "K_antes": K_antes,
        "K_depois": K_depois,
        "dK": K_depois - K_antes,  # deve ser ~0 em colisao elastica
        # Energia de cada bloco: mostra como K e redistribuida (Q3)
        "K1_antes": cinetica_bloco(m1, v1),
        "K2_antes": cinetica_bloco(m2, v2),
        "K1_depois": cinetica_bloco(m1, u1),
        "K2_depois": cinetica_bloco(m2, u2),
        "J1": J1,
        "J2": J2,
        "Fmed": forca_media(J1, dt_ms * 1e-3),  # converte ms -> s
        "dt_ms": dt_ms,
    }


def posicoes(res, t):
    """Posicao dos centros (x1, x2) e velocidades (vv1, vv2) no instante t (MRU por trechos)."""
    # Trecho 1 (antes do choque): x = x0 + v*t, com as velocidades iniciais.
    if (not res["colide"]) or t < res["tc"]:
        return (X1_0 + res["v1"] * t, X2_0 + res["v2"] * t, res["v1"], res["v2"])
    # Trecho 2 (depois do choque): parte da posicao que cada bloco tinha em tc
    # e continua em MRU com as velocidades finais u1 e u2.
    tc = res["tc"]
    xc1 = X1_0 + res["v1"] * tc
    xc2 = X2_0 + res["v2"] * tc
    return (
        xc1 + res["u1"] * (t - tc),
        xc2 + res["u2"] * (t - tc),
        res["u1"],
        res["u2"],
    )


# ===========================================================================
# INTERFACE
# ===========================================================================
def sem_zero_negativo(x):
    """Evita exibir '-0.000' quando x e apenas ruido de arredondamento.
    So troca o sinal de valores que ja apareceriam como 0.000 (3 casas)."""
    return 0.0 if abs(x) < 5e-4 else x


class Simulador:
    def __init__(self):
        self.t = 0.0
        self.pausado = False
        self._atualizando_controles = (
            False  # evita reiniciar varias vezes ao trocar de caso
        )
        self.res = None

        # O programa abre com o 1o caso do dicionario (Caso 1) ja carregado.
        primeiro = next(iter(CASOS.values()))
        self.fig = plt.figure(figsize=(13, 8))
        self.fig.suptitle(
            "ADO-3 - Colisoes elasticas (Opcao A)", fontsize=13, fontweight="bold"
        )
        self._criar_eixos()
        self._criar_controles(primeiro)
        self.reiniciar()
        # FuncAnimation chama self._quadro a cada 30 ms (R1)
        self.anim = FuncAnimation(
            self.fig, self._quadro, interval=30, cache_frame_data=False
        )

    # -------------------- construcao da tela --------------------
    def _criar_eixos(self):
        f = self.fig
        # Animacao
        self.ax = f.add_axes([0.06, 0.60, 0.56, 0.32])
        self.ax.set_xlim(-10, 16)  # janela original (nao alterada)
        self.ax.set_ylim(-0.6, 3.6)
        self.ax.set_xlabel("posicao x (m)")
        self.ax.axhline(0, color="k", lw=1.5)
        self.ax.set_yticks([])
        self.r1 = Rectangle((0, 0), 1, 1, fc="tab:blue", ec="k")
        self.r2 = Rectangle((0, 0), 1, 1, fc="tab:orange", ec="k")
        self.ax.add_patch(self.r1)
        self.ax.add_patch(self.r2)
        self.lbl1 = self.ax.text(
            0, 0, "1", ha="center", va="center", fontweight="bold", clip_on=True
        )
        self.lbl2 = self.ax.text(
            0, 0, "2", ha="center", va="center", fontweight="bold", clip_on=True
        )
        self.txt_tempo = self.ax.text(
            0.01,
            0.95,
            "",
            transform=self.ax.transAxes,
            va="top",
            family="monospace",
            fontsize=9,
        )
        self.txt_aviso = self.ax.text(
            0.5,
            0.55,
            "",
            transform=self.ax.transAxes,
            ha="center",
            va="center",
            color="firebrick",
            fontsize=12,
            fontweight="bold",
        )
        # Painel de resultados
        self.ax_painel = f.add_axes([0.65, 0.45, 0.33, 0.47])
        self.ax_painel.axis("off")
        self.txt_painel = self.ax_painel.text(
            0, 1, "", va="top", family="monospace", fontsize=9
        )
        # Graficos de barras (R4)
        self.ax_p = f.add_axes([0.06, 0.36, 0.25, 0.17])
        self.ax_k = f.add_axes([0.37, 0.36, 0.25, 0.17])
        self.barras_p = self.ax_p.bar(
            ["antes", "depois"], [0, 0], color=["tab:gray", "tab:green"]
        )
        self.barras_k = self.ax_k.bar(
            ["antes", "depois"], [0, 0], color=["tab:gray", "tab:red"]
        )
        self.ax_p.set_title("Momento linear total (kg.m/s)", fontsize=9)
        self.ax_k.set_title("Energia cinetica total (J)", fontsize=9)

    def _criar_controles(self, ini):
        f = self.fig

        def novo_slider(y, rotulo, vmin, vmax, v0, passo):
            ax = f.add_axes([0.12, y, 0.40, 0.025])
            s = Slider(ax, rotulo, vmin, vmax, valinit=v0, valstep=passo)
            s.on_changed(
                self._ao_mudar_controle
            )  # qualquer mudanca reinicia a simulacao (R2)
            return s

        self.s_m1 = novo_slider(0.24, "m1 (kg)", 0.5, 10.0, ini["m1"], 0.1)
        self.s_m2 = novo_slider(0.20, "m2 (kg)", 0.5, 10.0, ini["m2"], 0.1)
        self.s_v1 = novo_slider(0.16, "v1 (m/s)", -10.0, 10.0, ini["v1"], 0.1)
        self.s_v2 = novo_slider(0.12, "v2 (m/s)", -10.0, 10.0, ini["v2"], 0.1)
        self.s_dt = novo_slider(0.08, "dt (ms)", 1, 100, 10, 1)

        # Menu de casos: o RadioButtons e criado a partir das CHAVES de CASOS,
        # entao o "Caso 3" aparece sozinho como terceira opcao.
        ax_radio = f.add_axes([0.65, 0.17, 0.31, 0.22])
        ax_radio.set_title("Caso", fontsize=10)
        self.radio = RadioButtons(ax_radio, list(CASOS.keys()), active=0)
        self.radio.on_clicked(self._ao_escolher_caso)

        # Botoes
        self.b_pausa = Button(f.add_axes([0.65, 0.08, 0.14, 0.05]), "Pausar")
        self.b_reinicia = Button(f.add_axes([0.82, 0.08, 0.14, 0.05]), "Reiniciar")
        self.b_pausa.on_clicked(self._ao_pausar)
        self.b_reinicia.on_clicked(lambda _e: self.reiniciar())

    # -------------------- callbacks --------------------
    def _ao_mudar_controle(self, _valor):
        if not self._atualizando_controles:
            self.reiniciar()

    def _ao_escolher_caso(self, rotulo):
        # 'rotulo' e o texto da opcao clicada (ex.: "Caso 3: projetil pesado, alvo leve").
        # Usamos esse texto como chave para buscar m1, m2, v1, v2 em CASOS.
        caso = CASOS[rotulo]
        # A flag impede que cada set_val dispare um reinicio; reiniciamos so uma vez no fim.
        self._atualizando_controles = True
        for slider, chave in (
            (self.s_m1, "m1"),
            (self.s_m2, "m2"),
            (self.s_v1, "v1"),
            (self.s_v2, "v2"),
        ):
            slider.set_val(caso[chave])
        self._atualizando_controles = False
        self.reiniciar()

    def _ao_pausar(self, _evento):
        self.pausado = not self.pausado
        self.b_pausa.label.set_text("Continuar" if self.pausado else "Pausar")
        self.fig.canvas.draw_idle()

    # -------------------- logica --------------------
    def reiniciar(self):
        """Recalcula a fisica com os valores atuais e volta o tempo a zero."""
        self.t = 0.0
        self.res = calcular(
            self.s_m1.val, self.s_m2.val, self.s_v1.val, self.s_v2.val, self.s_dt.val
        )
        self._atualizar_painel()
        self._atualizar_barras()
        self._desenhar(0.0)
        self.fig.canvas.draw_idle()

    def _atualizar_painel(self):
        r = self.res
        linhas = [
            "VELOCIDADES (m/s)",
            f"  antes : v1 = {r['v1']:7.3f}   v2 = {r['v2']:7.3f}",
            f"  depois: u1 = {r['u1']:7.3f}   u2 = {r['u2']:7.3f}",
            "",
            "MOMENTO LINEAR (kg.m/s)",
            f"  p_antes  = {r['p_antes']:8.3f}",
            f"  p_depois = {r['p_depois']:8.3f}",
            "",
            "ENERGIA CINETICA (J)",
            f"  antes : K1 = {r['K1_antes']:7.3f}   K2 = {r['K2_antes']:7.3f}",
            f"  depois: K1 = {r['K1_depois']:7.3f}   K2 = {r['K2_depois']:7.3f}",
            f"  K_antes  = {r['K_antes']:8.3f}",
            f"  K_depois = {r['K_depois']:8.3f}",
            f"  dK       = {sem_zero_negativo(r['dK']):8.3f}",
            "",
            "IMPULSO (N.s) e FORCA MEDIA",
            f"  J1 = {r['J1']:8.3f}   J2 = {r['J2']:8.3f}",
            f"  Fmed = {r['Fmed']:.1f} N   (dt = {r['dt_ms']:.0f} ms)",
        ]
        if not r["colide"]:
            linhas += ["", "** SEM COLISAO (v1 <= v2) **"]
        self.txt_painel.set_text("\n".join(linhas))

    def _atualizar_barras(self):
        r = self.res
        for barras, ax, a, d in (
            (self.barras_p, self.ax_p, r["p_antes"], r["p_depois"]),
            (self.barras_k, self.ax_k, r["K_antes"], r["K_depois"]),
        ):
            barras[0].set_height(a)
            barras[1].set_height(d)
            # Ajusta o eixo y para caber a maior barra (e valores negativos, se houver)
            topo = max(a, d, 0.0)
            base = min(a, d, 0.0)
            if topo == 0 and base == 0:
                topo = 1.0
            ax.set_ylim(base * 1.3, topo * 1.3)

    def _desenhar(self, t):
        r = self.res
        x1, x2, vv1, vv2 = posicoes(r, t)  # posicoes e velocidades no instante t
        h1, h2 = r["h1"], r["h2"]
        # Retangulo: canto inferior esquerdo = (x - meia-largura, 0); largura = altura = 2*h
        self.r1.set_xy((x1 - h1, 0))
        self.r1.set_width(2 * h1)
        self.r1.set_height(2 * h1)
        self.r2.set_xy((x2 - h2, 0))
        self.r2.set_width(2 * h2)
        self.r2.set_height(2 * h2)
        self.lbl1.set_position((x1, h1))
        self.lbl2.set_position((x2, h2))
        # Esconde o numero do bloco quando ele sai da janela (acontece com o bloco 2 no Caso 3)
        xmin, xmax = self.ax.get_xlim()
        self.lbl1.set_visible(xmin <= x1 <= xmax)
        self.lbl2.set_visible(xmin <= x2 <= xmax)
        self.txt_tempo.set_text(
            f"t = {t:5.2f} s   v1 = {vv1:6.2f} m/s   v2 = {vv2:6.2f} m/s"
        )
        self.txt_aviso.set_text(
            ""
            if r["colide"]
            else "Sem colisao: v1 <= v2\n(o bloco 1 nao alcanca o bloco 2)"
        )

    def _tempo_final(self):
        r = self.res
        tc = r["tc"]

        # >>> PARTE 3: este "if" so e executado quando o Caso 3 esta selecionado no menu
        # (e ha colisao com o bloco 2 indo para a direita). Depois do choque o bloco 2
        # anda em MRU, entao o tempo ate x = X_PARADA_CASO3 e distancia / velocidade:
        #     dt = (X_PARADA_CASO3 - xc2) / u2
        # onde xc2 e a posicao do centro do bloco 2 no instante do choque.
        if self.radio.value_selected == NOME_CASO3 and tc is not None and r["u2"] > 0:
            xc2 = X2_0 + r["v2"] * tc
            return tc + max(0.0, (X_PARADA_CASO3 - xc2) / r["u2"])

        # Casos 1 e 2 (e qualquer outro): codigo original, sem alteracao.
        # A animacao para T_APOS_CHOQUE segundos depois do choque
        # (ou 3 s + T_APOS_CHOQUE quando nao ha colisao).
        return (tc if tc is not None else 3.0) + T_APOS_CHOQUE

    def _quadro(self, _i):
        # Chamada a cada quadro pelo FuncAnimation: avanca o tempo simulado e redesenha.
        if not self.pausado and self.t < self._tempo_final():
            self.t += DT_QUADRO
            self._desenhar(self.t)


def main():
    sim = Simulador()
    plt.show()
    return sim


if __name__ == "__main__":
    main()
