"""Backend Matplotlib para o navegador; não contém regras de física."""
import asyncio
import traceback
from matplotlib.backend_bases import FigureManagerBase, TimerBase, _Backend, MouseEvent, KeyEvent
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib._pylab_helpers import Gcf

bridge = None


def configure(output):
    global bridge
    bridge = output


def _error():
    if bridge is not None:
        bridge.error(traceback.format_exc())


class BrowserTimer(TimerBase):
    def __init__(self, *args, **kwargs):
        self._handle = None
        self._running = False
        super().__init__(*args, **kwargs)

    def _schedule(self):
        self._handle = asyncio.get_event_loop().call_later(self.interval / 1000, self._tick)

    def _timer_start(self):
        self._timer_stop()
        self._running = True
        self._schedule()

    def _timer_stop(self):
        self._running = False
        if self._handle is not None:
            self._handle.cancel()
            self._handle = None

    def _timer_set_interval(self):
        if self._running and self._handle is not None:
            self._handle.cancel()
            self._schedule()

    def _tick(self):
        self._handle = None
        if not self._running:
            return
        try:
            self._on_timer()
        except Exception:
            self._timer_stop()
            _error()
        if self.single_shot:
            self._running = False
        if self._running and self._handle is None:
            self._schedule()


class BrowserManager(FigureManagerBase):
    def show(self):
        self.canvas.draw()


class BrowserCanvas(FigureCanvasAgg):
    manager_class = BrowserManager
    # O canvas recebe quadros completos. O Matplotlib usa seu fallback nativo
    # para animações que solicitam blit=True; o código original não é alterado.
    supports_blit = False
    _timer_cls = BrowserTimer

    def __init__(self, figure=None):
        self._pending = False
        super().__init__(figure)

    def draw(self):
        super().draw()
        if bridge is not None:
            w, h = self.get_width_height()
            bridge.paint(w, h, bytes(self.buffer_rgba()))

    def draw_idle(self):
        if not self._pending:
            self._pending = True
            asyncio.get_event_loop().call_soon(self._draw_scheduled)

    def _draw_scheduled(self):
        self._pending = False
        try:
            self.draw()
        except Exception:
            _error()


@_Backend.export
class BrowserBackend(_Backend):
    FigureCanvas = BrowserCanvas
    FigureManager = BrowserManager


def dispatch(name, x, y, button=0, step=0, key=''):
    manager = Gcf.get_active()
    if manager is None:
        return
    canvas = manager.canvas
    if name in ('key_press_event', 'key_release_event'):
        event = KeyEvent(name, canvas, key, x, y)
    else:
        event = MouseEvent(name, canvas, x, y, button=button or None, step=step)
    canvas.callbacks.process(name, event)
