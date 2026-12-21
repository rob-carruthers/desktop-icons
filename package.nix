{
  lib,
  python314Packages,
  wrapGAppsHook3,
  gobject-introspection,
  gtk3,
  gtk-layer-shell,
  glib,
  gdk-pixbuf,
  librsvg,
  hicolor-icon-theme,
}:

python314Packages.buildPythonApplication {
  pname = "desktop-icons";
  version = (lib.importTOML ./pyproject.toml).project.version;
  pyproject = true;
  src = ./.;

  build-system = [ python314Packages.uv-build ];
  dependencies = [ python314Packages.pygobject3 ];

  nativeBuildInputs = [
    wrapGAppsHook3
    gobject-introspection
  ];
  buildInputs = [
    gtk3
    gtk-layer-shell
    glib
    gdk-pixbuf
    librsvg
    hicolor-icon-theme
  ];

  # Python's wrapper and the GApps wrapper would otherwise double-wrap;
  # feed the GApps environment into Python's wrapper instead.
  dontWrapGApps = true;
  preFixup = ''
    makeWrapperArgs+=("''${gappsWrapperArgs[@]}")
  '';

  meta = {
    description = "Simple desktop icons/launchers for Wayland";
    mainProgram = "desktop-icons";
  };
}
