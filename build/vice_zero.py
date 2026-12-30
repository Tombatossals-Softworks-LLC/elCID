"""Win the native El Cid without a single deed, on an isolated D81 in VICE.

Run python build/vice_zero.py --target 64 from the
repository root. Requires the GTK3 VICE binaries on PATH.
"""
from pathlib import Path
import argparse
import hashlib
import vice_smoke as V


def main(v, out):
    V.boot(v)
    ui = V.Native(v, out, secrets=False)
    ui.start()
    for cmd, room in (("recupera", 1), ("coge el manto", 1), ("deshaz", 1), ("ve al este", 2),
                      ("deshaz", 1), ("pista", 1), ("gestas", 1)):
        ui.check(ui.command(cmd), room, 0)
    print("No save / DESHAZ on inventory + movement / hints OK", flush=True)
    score = ui.follow("ninguna", lambda room: ui.retry() if room == 4 else None)
    if score or ui.picture != 39:
        raise RuntimeError(f"Expected the plain ending, got {score}/12 and picture {ui.picture}")
    v.capture(out, "normal", 39)
    ui.home()
    print("0/12 victory, frame 39 exact, epilogue and replay OK", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--target", choices=["64", "128"], default="64")
    ap.add_argument("--ntsc", action="store_true")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    disk = V.ROOT / f"leyenda{args.target}.d81"
    out = args.out
    if out:
        out.mkdir(exist_ok=True, parents=True)
    print(disk, hashlib.sha256(disk.read_bytes()).hexdigest(), flush=True)
    with V.machine(args.target == "128", disk, args.ntsc) as v:
        main(v, out)
