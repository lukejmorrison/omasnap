import os
import shutil

from gi import require_version

require_version("Nautilus", "4.1")

from gi.repository import GObject, Gio, Nautilus


SUPPORTED_MIME_PREFIXES = ("image/",)
SUPPORTED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".gif",
    ".bmp",
    ".tif",
    ".tiff",
    ".avif",
    ".heic",
    ".heif",
    ".jxl",
    ".ppm",
    ".pgm",
    ".pbm",
    ".xpm",
}


class EditInOmaSnapAction(GObject.GObject, Nautilus.MenuProvider):
    def _resolve_binary(self):
        candidates = [
            os.path.expanduser("~/.local/bin/omasnap"),
            os.path.expanduser("~/dev/omasnap/build/omasnap"),
        ]
        which = shutil.which("omasnap")
        if which:
            candidates.append(which)

        for path in candidates:
            if path and os.path.isfile(path) and os.access(path, os.X_OK):
                return path
        return None

    def _is_supported(self, file):
        if file.is_directory():
            return False

        mime = file.get_mime_type() or ""
        if mime.startswith(SUPPORTED_MIME_PREFIXES):
            return True

        location = file.get_location()
        if not location:
            return False
        path = (location.get_path() or "").lower()
        return any(path.endswith(ext) for ext in SUPPORTED_EXTENSIONS)

    def _selected_path(self, files):
        if len(files) != 1:
            return None

        file = files[0]
        if not self._is_supported(file):
            return None

        location = file.get_location()
        if not location:
            return None
        return location.get_path()

    def _make_item(self, path):
        item = Nautilus.MenuItem(
            name="OmaSnapNautilus::edit_in_omasnap",
            label="Edit in OmaSnap",
            icon="camera-photo",
        )
        item.connect("activate", self._on_activate, path)
        return item

    def _on_activate(self, _menu, path):
        binary = self._resolve_binary()
        if not binary or not path:
            return

        Gio.Subprocess.new(
            [binary, "--file", path],
            Gio.SubprocessFlags.NONE,
        )

    def get_file_items(self, *args):
        files = args[0] if len(args) == 1 else args[1]
        if not self._resolve_binary():
            return []

        path = self._selected_path(files)
        if not path:
            return []

        return [self._make_item(path)]
