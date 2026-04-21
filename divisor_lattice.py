from bokeh.io import curdoc

from plot_explorer.controller import PlotController
from plot_explorer.model import PlotModel
from plot_explorer.view import PlotView


def build_document(doc):
    model = PlotModel()
    view = PlotView(model)
    controller = PlotController(model, view)
    controller.initial_render()
    doc.add_root(view.layout())
    doc.add_next_tick_callback(view.activate_key_listener)
    doc.title = "Plot Explorer - Divisor Lattice"
    return controller


build_document(curdoc())
