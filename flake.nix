
{
  description = "desktop-icons development environment";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = import nixpkgs { inherit system; };
    in
    {
      overlays.default = final: _prev: {
        desktop-icons = final.callPackage ./package.nix { };
      };

      packages.${system}.default = pkgs.callPackage ./package.nix { };

      apps.${system}.default = {
        type = "app";
        program = "${self.packages.${system}.default}/bin/desktop-icons";
      };

      devShells.${system}.default = pkgs.mkShell {
        nativeBuildInputs = [ pkgs.pkg-config pkgs.gobject-introspection pkgs.python3 ];
        buildInputs = [
          pkgs.cairo
          pkgs.gdk-pixbuf
          pkgs.glib
          pkgs.gtk3
          pkgs.gtk-layer-shell
          pkgs.hicolor-icon-theme
          pkgs.libffi
          pkgs.librsvg
        ];
        env.UV_PYTHON_DOWNLOADS = "never";
      };
    };
}
