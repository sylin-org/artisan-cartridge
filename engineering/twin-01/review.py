"""Generate one offline HTML review from the exported TWIN solids."""
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
WORKBENCH = HERE.parent / "workbench"
if str(WORKBENCH) not in sys.path:
    sys.path.insert(0, str(WORKBENCH))

from viewer import _mesh


def build(folder: Path, output: Path) -> None:
    names = ["caddy", "shell"] + [
        f"{channel}-{part}" for channel in ("A", "B")
        for part in ("board", "lan", "usb2", "usb3", "power", "lead")
    ]
    meshes = {name: _mesh(folder / f"{name}.stl") for name in names}
    source = (WORKBENCH / "viewer.html").read_text(encoding="utf-8")
    page = (HERE / "review.html").read_text(encoding="utf-8")

    # Share the workbench's UI, camera interaction and CPU rasterizer. Keep
    # view fitting and part motion here since every part but the shell moves.
    def fragment(first, last):
        start = source.index(first)
        return source[start:source.index(last, start)]

    substitutions = {
        "__BASE_CSS__": fragment("*{box-sizing", "</style>"),
        "__INTERACTION__": fragment("function magnify(", "by('floor').oninput"),
        "__RASTER__": fragment("for(const {points,faces,rgb} of parts)", "// Measure the actual"),
        "__MESHES__": json.dumps(meshes, separators=(",", ":"), allow_nan=False),
    }
    for token, value in substitutions.items():
        if page.count(token) != 1:
            raise ValueError(f"Missing or repeated placeholder {token}")
        page = page.replace(token, value.rstrip())
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
