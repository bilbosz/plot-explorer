from blinker import Namespace

_ns = Namespace()

k_changed = _ns.signal("k_changed")
range_changed = _ns.signal("range_changed")
key_step = _ns.signal("key_step")
recomputed = _ns.signal("recomputed")
