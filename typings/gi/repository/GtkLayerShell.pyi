from enum import IntEnum

from gi.repository import Gdk, Gtk


class Layer(IntEnum):
    BACKGROUND = 0
    BOTTOM = 1
    TOP = 2
    OVERLAY = 3
    ENTRY_NUMBER = 4


class Edge(IntEnum):
    LEFT = 0
    RIGHT = 1
    TOP = 2
    BOTTOM = 3
    ENTRY_NUMBER = 4


class KeyboardMode(IntEnum):
    NONE = 0
    EXCLUSIVE = 1
    ON_DEMAND = 2
    ENTRY_NUMBER = 3


def init_for_window(window: Gtk.Window) -> None: ...
def is_supported() -> bool: ...
def is_layer_window(window: Gtk.Window) -> bool: ...
def set_layer(window: Gtk.Window, layer: Layer) -> None: ...
def get_layer(window: Gtk.Window) -> Layer: ...
def set_monitor(window: Gtk.Window, monitor: Gdk.Monitor) -> None: ...
def set_anchor(window: Gtk.Window, edge: Edge, anchor_to_edge: bool) -> None: ...
def set_margin(window: Gtk.Window, edge: Edge, margin_size: int) -> None: ...
def set_exclusive_zone(window: Gtk.Window, exclusive_zone: int) -> None: ...
def auto_exclusive_zone_enable(window: Gtk.Window) -> None: ...
def set_keyboard_mode(window: Gtk.Window, mode: KeyboardMode) -> None: ...
def set_namespace(window: Gtk.Window, name_space: str) -> None: ...
