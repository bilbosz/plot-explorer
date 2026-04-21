import numpy as np

from . import math_core, signals


class PlotController:
    def __init__(self, model, view):
        self.model = model
        self.view = view
        self._syncing_widgets = False
        self._wire_bokeh_events()
        self._wire_blinker_signals()

    def _wire_bokeh_events(self):
        v = self.view
        v.k_slider.on_change("value", self._on_slider_change)
        v.k_input.on_change("value", self._on_input_change)
        v.figure.x_range.on_change("start", self._on_range_change)
        v.figure.x_range.on_change("end", self._on_range_change)
        v.figure.y_range.on_change("start", self._on_range_change)
        v.figure.y_range.on_change("end", self._on_range_change)
        v.dec_button.on_click(lambda: signals.key_step.send(self, delta=-1))
        v.inc_button.on_click(lambda: signals.key_step.send(self, delta=1))
        v.key_trigger.on_change("data", self._on_key_trigger)

    def _wire_blinker_signals(self):
        signals.k_changed.connect(self._on_k_changed, weak=False)
        signals.range_changed.connect(self._on_range_recompute, weak=False)
        signals.key_step.connect(self._on_key_step, weak=False)

    def _on_slider_change(self, attr, old, new):
        if self._syncing_widgets:
            return
        self.model.set_k(new)

    def _on_input_change(self, attr, old, new):
        if self._syncing_widgets or new is None:
            return
        self.model.set_k(new)

    def _on_range_change(self, attr, old, new):
        f = self.view.figure
        vals = (f.x_range.start, f.x_range.end, f.y_range.start, f.y_range.end)
        if any(v is None or not np.isfinite(v) for v in vals):
            return
        self.model.set_ranges(*vals)

    def _on_key_trigger(self, attr, old, new):
        delta = self.view.key_trigger.data["delta"][0]
        if delta:
            signals.key_step.send(self, delta=delta)

    def _on_key_step(self, sender, delta):
        current = self.view.k_input.value or 0
        self.model.set_k(current + delta)

    def _on_k_changed(self, sender, k):
        self._syncing_widgets = True
        try:
            if k > self.view.k_slider.end:
                self.view.k_slider.end = k
            self.view.k_slider.value = k
            self.view.k_input.value = k
        finally:
            self._syncing_widgets = False
        self._recompute()

    def _on_range_recompute(self, sender):
        self._recompute()

    def _recompute(self):
        m = self.model
        x, y = math_core.compute(m.k, m.x_min, m.x_max)
        self.view.curve_source.data = dict(x=x, y=y)
        px, py = math_core.half_points_below(m.k, m.x_min, m.x_max, m.y_min, m.y_max)
        self.view.below_source.data = dict(x=px, y=py)
        cx, cy = math_core.half_points_on_curve(m.k, m.x_min, m.x_max, m.y_min, m.y_max)
        self.view.on_curve_source.data = dict(x=cx, y=cy)

        first10 = math_core.first_n_on_curve(m.k, 10)
        pairs_text = ", ".join(f"({_fmt(a)},{_fmt(b)})" for a, b in first10) if first10 else "none"
        divs_text = (
            ", ".join(f"{_fmt(b)}·{_fmt(b + 2 * a)}" for a, b in first10) if first10 else "none"
        )
        self.view.count_div.text = (
            f"Half-lattice points: {len(px)}  |  On curve: {len(cx)}<br>"
            f"Pairs: {pairs_text}<br>"
            f"Dividers: {divs_text}"
        )
        self._update_history(m.k)
        self.view.figure.title.text = f"f(x) = sqrt(x^2 + k) - x   (k = {m.k:.2f})"
        signals.recomputed.send(self)

    def _update_history(self, k):
        k_max = int(k)
        ks, pairs_col, divs_col = [], [], []
        for ki in range(1, k_max + 1):
            pts = math_core.first_n_on_curve(float(ki), 10)
            if not pts:
                continue
            ks.append(ki)
            pairs_col.append(", ".join(f"({_fmt(a)},{_fmt(b)})" for a, b in pts))
            divs_col.append(", ".join(f"{_fmt(b)}·{_fmt(b + 2 * a)}" for a, b in pts))
        self.view.history_source.data = dict(k=ks, pairs=pairs_col, dividers=divs_col)

    def initial_render(self):
        self._recompute()


def _fmt(v):
    return f"{int(v)}" if float(v).is_integer() else f"{v:g}"
