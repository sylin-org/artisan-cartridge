"""Pack the five placed binary STL meshes into a local, offline review."""
import json
import math
from pathlib import Path
from struct import iter_unpack, unpack_from


PARTS = ("lower", "upper", "left", "right", "floor")


def _mesh(path: Path) -> dict:
    data = path.read_bytes()
    if (len(data) < 134 or len(data) != 84 + 50 * unpack_from("<I", data, 80)[0]):
        raise ValueError(f"Invalid binary STL: {path.name}")
    points, faces = {}, []
    for tri in iter_unpack("<12fH", data[84:]):
        face = []
        for start in (3, 6, 9):
            xyz = tri[start:start + 3]
            if not all(map(math.isfinite, xyz)):
                raise ValueError(f"Nonfinite coordinate in {path.name}")
            face.append(points.setdefault(xyz, len(points)))
        faces.append(face)
    return {"vertices": list(points), "faces": faces}


def _assembly(ref: Path) -> dict:
    meshes = {part: _mesh(ref / f"{part}.stl") for part in PARTS}
    # Lower roof top defines the pitch. Locating lugs project below z = 0.
    xs, ys, zs = zip(*meshes["lower"]["vertices"])
    def leading(z):
        return round(min(y for y,h in zip(ys,zs) if abs(z-h)<1e-5), 5)
    return dict(meshes=meshes, width=max(xs)-min(xs), depth=max(ys)-min(ys),
                pitch=max(zs), foot=leading(0), roof=leading(max(zs)))


def build(ref: Path, output: Path, alternate: Path | None = None) -> None:
    models = [_assembly(ref)]
    if alternate is not None:
        other = _assembly(alternate)
        if any(models[0][axis] != other[axis] for axis in ("width", "depth")):
            raise ValueError("Pitch comparison requires the same shell footprint")
        if models[0]["pitch"] == other["pitch"]:
            raise ValueError("Pitch comparison requires two different heights")
        models.append(other)
    page = Path(__file__).with_name("viewer.html").read_text(encoding="utf-8")
    values = {
        "__WIDTH__": f"{models[0]['width']:g}",
        "__DEPTH__": f"{models[0]['depth']:g}",
        "__TRAVEL__": str(math.ceil(models[0]["depth"]) + 10),
        "__MESHES__": json.dumps(models, separators=(",", ":")),
    }
    for token, value in values.items():
        if token not in page:
            raise ValueError(f"Missing {token} placeholder")
        page = page.replace(token, value)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8", newline="\n")
