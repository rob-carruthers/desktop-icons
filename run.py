"""Simple desktop icons/launchers."""

import logging
from pathlib import Path

import gi

gi.require_version("Gdk", "3.0")  # ty: ignore[missing-attribute]
gi.require_version("GtkLayerShell", "0.1")  # ty: ignore[missing-attribute]
gi.require_version("Gtk", "3.0")  # ty: ignore[missing-attribute]

from gi.repository import (  # noqa: E402
    Gdk,  # ty: ignore[missing-module-member]
    Gio,  # ty: ignore[missing-module-member]
    GioUnix,  # ty: ignore[missing-module-member]
    GLib,  # ty: ignore[missing-module-member]
    Gtk,  # ty: ignore[missing-module-member]
    GtkLayerShell,  # ty: ignore[missing-module-member]
    Pango,  # ty: ignore[missing-module-member]
)

# TODO: don't harcode this
CSS_FILE = Path("./style.css")
DEFAULT_CSS = b"window { background: transparent; }"
DESKTOP_PATH = Path.home() / "Desktop"
ICON_SIZE = 48
ROWS = 6

logger = logging.getLogger("desktop-icons")
logging.basicConfig()


def setup_layer_shell(win: Gtk.Window) -> None:
    """Pin the window to the background layer, covering only the needed portion of the output."""
    GtkLayerShell.init_for_window(win)  # must run before the window is realised
    GtkLayerShell.set_layer(win, GtkLayerShell.Layer.BACKGROUND)

    # Set anchor to top-left of screen
    for edge in (GtkLayerShell.Edge.TOP, GtkLayerShell.Edge.LEFT):
        GtkLayerShell.set_anchor(win, edge, True)  # noqa: FBT003
    GtkLayerShell.set_exclusive_zone(win, 0)

    GtkLayerShell.set_margin(win, GtkLayerShell.Edge.TOP, 8)
    GtkLayerShell.set_margin(win, GtkLayerShell.Edge.LEFT, 8)
    GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.ON_DEMAND)


def apply_css(win: Gtk.Window) -> None:
    """Make the window transparent, then layer default and user styling."""
    screen = win.get_screen()
    win.set_visual(screen.get_rgba_visual())  # None without compositing support

    defaults = Gtk.CssProvider()
    defaults.load_from_data(DEFAULT_CSS)
    Gtk.StyleContext.add_provider_for_screen(
        screen,
        defaults,
        Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
    )

    if not CSS_FILE.exists():
        return

    user = Gtk.CssProvider()
    try:
        user.load_from_path(str(CSS_FILE))
    except GLib.Error as e:
        logger.warning("Ignoring %s: %s", CSS_FILE, e.message)
        return
    Gtk.StyleContext.add_provider_for_screen(screen, user, Gtk.STYLE_PROVIDER_PRIORITY_USER)


def make_item(app_info: GioUnix.DesktopAppInfo) -> Gtk.Box:
    """Make a launcher item from an app info."""
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    icon = app_info.get_icon() or Gio.ThemedIcon.new("application-x-executable")
    box_icon = Gtk.Image.new_from_gicon(icon, Gtk.IconSize.DIALOG)
    box_icon.set_pixel_size(ICON_SIZE)

    label = Gtk.Label(label=app_info.get_name())
    label.set_line_wrap(True)
    label.set_width_chars(10)
    label.set_max_width_chars(10)
    label.set_justify(Gtk.Justification.CENTER)
    label.set_ellipsize(Pango.EllipsizeMode.END)

    box.add(box_icon)
    box.add(label)

    return box


def make_grid(app_infos: list[GioUnix.DesktopAppInfo]) -> Gtk.FlowBox:
    """Make grid of double-clickable launchers."""
    flowbox = Gtk.FlowBox()
    flowbox.set_orientation(Gtk.Orientation.VERTICAL)
    flowbox.set_min_children_per_line(ROWS)
    flowbox.set_max_children_per_line(ROWS)
    flowbox.set_activate_on_single_click(False)

    for app_info in app_infos:
        flowbox.add(make_item(app_info))

    launch_ctx = Gdk.Display.get_default().get_app_launch_context()

    def on_activated(_flowbox: Gtk.FlowBox, child: Gtk.FlowBoxChild) -> None:
        app_info = app_infos[child.get_index()]
        try:
            app_info.launch([], launch_ctx)
        except GLib.Error as e:
            logger.warning("Failed to launch %s: %s", app_info.get_name(), e.message)

    flowbox.connect("child-activated", on_activated)

    return flowbox


def load_app_infos() -> list[GioUnix.DesktopAppInfo]:
    """Load app info data from desktop icons."""
    app_infos = []
    for path in DESKTOP_PATH.glob("*.desktop"):
        app_info = GioUnix.DesktopAppInfo.new_from_filename(str(path))
        if app_info is None or not app_info.should_show():
            continue
        app_infos.append(app_info)
    return sorted(app_infos, key=lambda app_info: app_info.get_name().casefold())


def main() -> None:
    """Set up the window, create icons, set up layer shell, and launch."""
    win = Gtk.Window()
    win.add(make_grid(load_app_infos()))
    setup_layer_shell(win)
    apply_css(win)
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
