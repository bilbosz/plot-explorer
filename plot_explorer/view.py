from pathlib import Path

from bokeh.layouts import column, row
from bokeh.models import Button, ColumnDataSource, CustomJS, DataTable, Div, NumericInput, Slider, TableColumn
from bokeh.plotting import figure

_STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
_JS_PATH = _STATIC_DIR / "key_listener.js"


class PlotView:
    def __init__(self, model):
        self.curve_source = ColumnDataSource(data=dict(x=[], y=[]))
        self.below_source = ColumnDataSource(data=dict(x=[], y=[]))
        self.on_curve_source = ColumnDataSource(data=dict(x=[], y=[]))

        self.figure = figure(
            title=f"f(x) = sqrt(x^2 + k) - x   (k = {model.k})",
            x_axis_label="x",
            y_axis_label="f(x)",
            sizing_mode="stretch_both",
            x_range=(model.x_min, model.x_max),
            y_range=(model.y_min, model.y_max),
        )
        self.figure.line("x", "y", source=self.curve_source, line_width=2, color="blue")
        self.figure.scatter("x", "y", source=self.below_source, size=5, color="red", alpha=0.6)
        self.figure.scatter("x", "y", source=self.on_curve_source, size=8, color="green")

        self.k_slider = Slider(start=0, end=1000.0, value=model.k, step=1.0, title="k")
        self.k_input = NumericInput(value=model.k, low=0, mode="float", title="k value")
        self.count_div = Div(text="Half-lattice points: 0")
        self.dec_button = Button(label="-1", width=50)
        self.inc_button = Button(label="+1", width=50)

        self.history_source = ColumnDataSource(data=dict(k=[], pairs=[], dividers=[]))
        self.history_table = DataTable(
            source=self.history_source,
            columns=[
                TableColumn(field="k", title="k", width=60),
                TableColumn(field="pairs", title="pairs", width=200),
                TableColumn(field="dividers", title="dividers", width=200),
            ],
            width=500,
            sizing_mode="stretch_height",
            index_position=None,
            autosize_mode="none",
        )

        self.key_trigger = ColumnDataSource(data=dict(delta=[0], tick=[0]))
        self.key_listener = Div(text="", width=0, height=0, stylesheets=[])
        self.key_listener.js_on_change(
            "text",
            CustomJS(args=dict(src=self.key_trigger), code=_JS_PATH.read_text()),
        )

    def layout(self):
        return column(
            row(
                self.k_slider,
                self.dec_button,
                self.inc_button,
                self.k_input,
                self.count_div,
                self.key_listener,
            ),
            row(
                self.figure,
                self.history_table,
                sizing_mode="stretch_both",
            ),
            sizing_mode="stretch_both",
        )

    def activate_key_listener(self):
        self.key_listener.text = "ready"
