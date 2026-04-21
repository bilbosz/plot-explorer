from . import signals


class PlotModel:
    def __init__(self, k=1.0, x_range=(0.0, 20.0), y_range=(0.0, 20.0)):
        self.k = k
        self.x_min, self.x_max = x_range
        self.y_min, self.y_max = y_range

    def set_k(self, value):
        if value is None:
            return
        value = max(0.0, float(value))
        if value == self.k:
            return
        self.k = value
        signals.k_changed.send(self, k=value)

    def set_ranges(self, x_min, x_max, y_min, y_max):
        changed = (
            x_min != self.x_min
            or x_max != self.x_max
            or y_min != self.y_min
            or y_max != self.y_max
        )
        self.x_min, self.x_max = x_min, x_max
        self.y_min, self.y_max = y_min, y_max
        if changed:
            signals.range_changed.send(self)

    def ranges(self):
        return self.x_min, self.x_max, self.y_min, self.y_max
