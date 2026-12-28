"""Scan flatbed pages with SANE and assemble them into one PDF.

The text and image modes, and their resolutions, follow GNOME Document Scanner.
"""

import os
import re
import sys
from enum import Enum
from pathlib import Path
from typing import Annotated, Optional

import img2pdf
import sh
from PIL import Image
from typer import Argument, Option

Image.MAX_IMAGE_PIXELS = None  # A4 at 1200 dpi exceeds Pillow's default limit.

FALLBACK_SETTINGS = {'text-dpi': 150, 'photo-dpi': 300, 'jpeg-quality': 75}


class Mode(str, Enum):
    """Document Scanner's scan mode."""

    text = 'text'
    image = 'image'


class Rotation(str, Enum):
    """Clockwise rotation in degrees."""

    none = '0'
    right = '90'
    half = '180'
    left = '270'


# The SANE colour mode and the Document Scanner resolution key for each mode.
MODES = {
    Mode.text: ('Grayscale', 'text-dpi'),
    Mode.image: ('Color', 'photo-dpi'),
}


def _setting(key: str) -> int:
    """Read a Document Scanner preference, or its fallback."""
    try:
        return int(sh.gsettings.get('org.gnome.SimpleScan', key))
    except (sh.CommandNotFound, sh.ErrorReturnCode, ValueError):
        return FALLBACK_SETTINGS[key]


def _find_device() -> str:
    """Return the only connected scanner."""
    listing = str(sh.scanimage('--formatted-device-list=%d%n'))
    devices = [line for line in listing.splitlines() if line.strip()]
    if len(devices) != 1:
        sys.exit(f'Expected one scanner, found {len(devices)}: {devices}')
    return devices[0]


def _compress(scan: Path, target: Path, dpi: tuple[int, int]) -> None:
    """Save a scan as it will appear in the PDF: grey as PNG, colour as JPEG."""
    with Image.open(scan) as image:
        if image.mode == 'L':
            # Four grey levels, as Document Scanner saves text.
            levels = image.point(lambda value: value // 64)
            levels.putpalette([
                channel for level in (0, 85, 170, 255) for channel in [level] * 3
            ])
            levels.save(target, bits=2, optimize=True, dpi=dpi)
        else:
            image.convert('RGB').save(
                target, quality=_setting('jpeg-quality'), dpi=dpi,
            )


def page(
    directory: Annotated[Path, Argument(help="Directory for this document's pages.")],
    mode: Annotated[Mode, Option(help='Grayscale text or a colour image.')] = Mode.text,
    resolution: Annotated[
        Optional[int],
        Option(help="Dots per inch; defaults to Document Scanner's preference."),
    ] = None,
    area: Annotated[str, Option(help='SANE scan area.')] = 'Auto Detect',
    device: Annotated[Optional[str], Option(help='SANE device name.')] = None,
):
    """Scan the sheet on the glass to the next numbered page."""
    color_mode, resolution_key = MODES[mode]
    resolution = resolution or _setting(resolution_key)
    os.umask(0o077)
    directory.mkdir(parents=True, exist_ok=True)

    numbers = [
        int(match[1])
        for path in directory.iterdir()
        if (match := re.fullmatch(r'page-(\d+)\.(?:png|jpg)', path.name))
    ]
    target = directory / f'page-{max(numbers, default=0) + 1:03}'
    target = target.with_suffix('.png' if mode is Mode.text else '.jpg')
    partial = target.with_suffix('.partial')

    sh.scanimage(
        '--device-name', device or _find_device(),
        '--mode', color_mode,
        '--resolution', resolution,
        '--scan-area', area,
        '--format=png',
        '--output-file', partial,
        _err=sys.stderr,
    )
    _compress(partial, target, dpi=(resolution, resolution))
    preview = target.with_suffix('.preview.jpg')
    with Image.open(target) as image:
        image = image.convert('RGB')
        image.thumbnail((1500, 1500))
        image.save(preview)
    partial.unlink()
    print(f'page: {target}\npreview: {preview}')


def assemble(
    output: Annotated[Path, Argument(help='PDF to create.')],
    pages: Annotated[list[Path], Argument(help='Pages in reading order.')],
    rotate: Annotated[
        Rotation, Option(help='Clockwise rotation of all pages.'),
    ] = Rotation.none,
):
    """Join the pages into a new PDF; refuse to overwrite a file."""
    document = img2pdf.convert(
        [str(path) for path in pages],
        rotation=img2pdf.Rotation[rotate.value],
    )

    os.umask(0o077)
    output.parent.mkdir(parents=True, exist_ok=True)
    # Mode `x` refuses to overwrite an existing document.
    with output.open('xb') as target:
        target.write(document)
    print(output)
