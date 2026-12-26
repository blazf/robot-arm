"""Print plates for the Bambu Lab P2S: one 3MF per plate, parts laid out on the 256 x 256 bed in print pose.

    /Users/blazf/Projects/hobby/mars-rover/.venv-cad/bin/python hardware/arm/plates.py

Writes hardware/arm/print/*.3mf. With Bambu Studio installed each file becomes a P2S project (0.20 mm, PLA).
Everything is set to black, AMS slot 1: change the filament in Bambu Studio if you want another colour.
write_plate and bambu.py are copied from the rover (hardware/truck2).
"""
import zipfile
from html import escape

import cadquery as cq

import arm
import bambu

OUT = arm.HERE / "print"
BED, MARGIN, GAP = 256.0, 8.0, 8.0


def mesh_xml(shape, dx, dy, dz):
    verts, tris = shape.tessellate(0.05, 0.1)
    index, welded, remap = {}, [], []
    for p in verts:                      # weld: one closed skin per part
        key = (round(p.x + dx, 4), round(p.y + dy, 4), round(p.z + dz, 4))
        if key not in index:
            index[key] = len(welded)
            welded.append(key)
        remap.append(index[key])
    tris = [(remap[a], remap[b], remap[c]) for a, b, c in tris]
    tris = [tr for tr in tris if len(set(tr)) == 3]
    v = "".join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in welded)
    tr = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris)
    return f"<mesh><vertices>{v}</vertices><triangles>{tr}</triangles></mesh>"


def write_plate(path, objects):
    """objects: list of (name, cq.Shape) in print pose. Laid out in rows, lowest point on the bed."""
    res, build = [], []
    x, y, row_h = MARGIN, MARGIN, 0.0
    for oid, (name, s) in enumerate(objects, 1):
        b = s.BoundingBox()
        if x + b.xlen > BED - MARGIN and x > MARGIN:
            x, y, row_h = MARGIN, y + row_h + GAP, 0.0
        if len(objects) == 1:            # a single part goes in the middle of the bed
            x, y = (BED - b.xlen) / 2, (BED - b.ylen) / 2
        res.append(f'<object id="{oid}" name="{escape(name)}" type="model">{mesh_xml(s, x - b.xmin, y - b.ymin, -b.zmin)}</object>')
        build.append(f'<item objectid="{oid}"/>')
        if x + b.xlen > BED or y + b.ylen > BED:
            raise ValueError(f"{path.name}: {name} does not fit on the bed")
        x += b.xlen + GAP
        row_h = max(row_h, b.ylen)
    model = ('<?xml version="1.0" encoding="UTF-8"?>'
             '<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<resources>{"".join(res)}</resources><build>{"".join(build)}</build></model>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",
                   '<?xml version="1.0" encoding="UTF-8"?>'
                   '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
                   '</Types>')
        z.writestr("_rels/.rels",
                   '<?xml version="1.0" encoding="UTF-8"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
                   'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", model)


def pocket_test():
    """A block cut out of the pedestal: the base servo's pocket, its four screw holes, nut slots and cable channel."""
    seat = arm.FOOT_T + arm.EAR_Z
    return arm.base().intersect(arm.box(-42, 22, -16, 20, 3, seat))


def rail_test():
    """A short plate A: the two rails that hug the horn, and the slot for the one M3 screw. Printed rails up."""
    return arm.plate_a(45).rotate((0, 0, 0), (1, 0, 0), 180)


def plates():
    return {
        "arm-plate-0-tests.3mf": [("pocket test (base servo)", pocket_test()), ("servo holder", arm.holder()),
                                  ("rail test (horn)", rail_test())],
        "arm-plate-1-foot.3mf": [("foot with pedestal", arm.base())],
        "arm-plate-2-console.3mf": [("console", arm.console()), ("console cover", arm.console_cover())],
        "arm-plate-3-retainer.3mf": [("retainer (two half rings)", arm.retainer())],
        "arm-plate-4-turret.3mf": [("turret with shoulder holder", arm.turret())],
    }


def main():
    OUT.mkdir(exist_ok=True)
    for fname, objects in plates().items():
        objects = [(n, s.val() if isinstance(s, cq.Workplane) else s) for n, s in objects]
        path = OUT / fname
        write_plate(path, objects)
        project = ""
        if bambu.available():            # make it a P2S project, every part on filament 1 (black)
            try:
                bambu.convert(path, path, [(n, [(n, "black")]) for n, _ in objects])
                project = "(Bambu project)"
            except Exception as e:       # the plain 3MF still opens in Bambu Studio
                project = f"(plain 3MF: {str(e)[:80]})"
        print(f"wrote print/{fname} {project}")
        for n, s in objects:
            b = s.BoundingBox()
            print(f"    {n:28s} {b.xlen:6.1f} x {b.ylen:5.1f} x {b.zlen:5.1f} mm   about {s.Volume() / 1000 * arm.PLA * arm.FILL:4.0f} g")


if __name__ == "__main__":
    main()
