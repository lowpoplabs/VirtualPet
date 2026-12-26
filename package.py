"""Builds the release zip: releases/BaandwidthFarms-<version>.zip

    python package.py

Build the firmware for both boards first (firmware\\build.ps1 -Board watch, then
-Board square). This builds the site from them, checks that each is for the
right board and carries the version in firmware/version.txt, and zips:

    README.md, CHANGELOG.md, LICENSE, INSTALL.txt
    installer/                  the built site: pages, browser installer, manifests
    installer/firmware/         the four parts the installer (or esptool) writes to the watch
    installer/firmware/square/  the same four for the square board

Entry names are written with forward slashes whatever the system.
"""
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# The name each board's firmware gives itself (board_name in board_bsp.c),
# and where the site build puts its parts.
BOARDS = {
    "watch": ("watch-2.06", "firmware"),
    "square": ("square-2.16", "firmware/square"),
}
OUT = ROOT / "site" / "out"


def check(board: str, version: str) -> None:
    """Stops unless this board's build is there, is for it, and has this version."""
    build = ROOT / "firmware" / f"build-{board}"
    app = build / "virtualpet.bin"
    if not app.exists():
        sys.exit(rf"no {board} firmware: run firmware\build.ps1 -Board {board} first")
    image = app.read_bytes()
    # The app description sits after the image and segment headers; its
    # version field is 32 bytes at offset 48.
    built = image[48:80].split(b"\0")[0].decode("ascii", "replace")
    if built != version:
        sys.exit(f"the firmware in {build.name} says version {built!r}, version.txt says "
                 f"{version!r}: rebuild it")
    # The installer cannot tell the boards apart, so a mix-up must stop here.
    for other, (name, _) in BOARDS.items():
        if (name.encode() in image) != (other == board):
            sys.exit(f"the firmware in {build.name} is not for the {board}: rebuild it")


def flash_line(board: str) -> str:
    """The end of the esptool command, from the same list the build wrote."""
    folder = OUT / BOARDS[board][1]
    lines = (ROOT / "firmware" / f"build-{board}" / "flash_args").read_text(
        encoding="utf-8").splitlines()
    parts = []
    for line in lines[1:]:
        m = re.match(r"^(0x[0-9a-fA-F]+)\s+(\S+)$", line.strip())
        if m:
            parts.append((int(m.group(1), 16), m.group(1), Path(m.group(2)).name))
    parts.sort()
    for _, _, name in parts:
        if not (folder / name).exists():
            sys.exit(f"site build did not copy {BOARDS[board][1]}/{name}")
    return lines[0].strip() + " " + " ".join(f"{addr} {name}" for _, addr, name in parts)


def main() -> None:
    version = (ROOT / "firmware" / "version.txt").read_text(encoding="utf-8").split()[0]
    for board in BOARDS:
        check(board, version)

    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    str(ROOT / "site" / "build.ps1"), "-Version", version], check=True)

    install = f"""Baandwidth Farms {version}
For the Waveshare ESP32-S3-Touch-AMOLED-2.06 watch and the square
ESP32-S3-Touch-AMOLED-2.16 board. Each has its own firmware, and the pet will
not start with the other's. "The watch" below means whichever you have.

Either way: plug the watch into a computer with a USB-C cable that carries
data. Erase the watch the first time only. When updating a watch that already
has a pet, do not erase, or the pet and its farm go too.

1. From the browser (Chrome or Edge)

   In this folder, run:

       python -m http.server --directory installer

   Open http://localhost:8000 and press the Install button for your
   board. The page also has the manual.

2. With esptool

   With COM5 changed to the watch's port. For the 2.06 watch, in the
   installer/firmware folder:

       esptool --chip esp32s3 -p COM5 write_flash {flash_line("watch")}

   For the 2.16 square board, in the installer/firmware/square folder:

       esptool --chip esp32s3 -p COM5 write_flash {flash_line("square")}

   Write the four parts separately, as above. The pet's save sits in flash
   between two of them, and one joined file would overwrite it.

Afterwards: swipe up, open Settings and set the clock.
"""

    releases = ROOT / "releases"
    releases.mkdir(exist_ok=True)
    target = releases / f"BaandwidthFarms-{version}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for name in ("README.md", "CHANGELOG.md", "LICENSE"):
            z.write(ROOT / name, name)
        z.writestr("INSTALL.txt", install)
        for p in sorted(OUT.rglob("*")):
            if p.is_file():
                z.write(p, "installer/" + p.relative_to(OUT).as_posix())
        count = len(z.namelist())
    print(f"{target.relative_to(ROOT)}: {count} entries, {target.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
