#!/usr/bin/env python3
"""Exporta cada cara a 300 ppp, al corte y con sangrado de 3 mm."""

from __future__ import annotations

import zipfile
from pathlib import Path

import numpy as np
import pymupdf as fitz

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "public" / "pistas-dominancia-es.pdf"
OUT_DIR = ROOT / "public" / "imprenta"
ZIP_PATH = ROOT / "public" / "cartas-imprenta-300ppp.zip"
PDF_PATH = OUT_DIR / "cartas-imprenta-300ppp.pdf"

DPI = 300
PT_PER_MM = 72 / 25.4
BLEED_MM = 3.0
TRIM_W_MM = 63.0
TRIM_H_MM = 88.0
BLEED_PT = BLEED_MM * PT_PER_MM

FULL_W = round((TRIM_W_MM + 2 * BLEED_MM) / 25.4 * DPI)  # 815
FULL_H = round((TRIM_H_MM + 2 * BLEED_MM) / 25.4 * DPI)  # 1110
TRIM_W = round(TRIM_W_MM / 25.4 * DPI)  # 744
TRIM_H = round(TRIM_H_MM / 25.4 * DPI)  # 1039

# Yellow cut guides measured on the translated sheet. Size is 63 × 88 mm.
CARDS = [
    (0, (51.59, 37.17, 230.17, 286.62), "01-introduccion-anverso", "track"),
    (0, (230.17, 37.17, 408.75, 286.62), "01-introduccion-reverso", "track"),
    (0, (51.59, 286.62, 230.17, 536.07), "02-estandar-a-anverso", "track"),
    (0, (230.17, 286.62, 408.75, 536.07), "02-estandar-a-reverso", "track"),
    (0, (51.59, 536.07, 230.17, 785.52), "03-estandar-b-anverso", "track"),
    (0, (230.17, 536.07, 408.75, 785.52), "03-estandar-b-reverso", "track"),
    (1, (141.59, 37.17, 320.17, 286.62), "04-dificil-a-anverso", "track"),
    (1, (320.17, 37.17, 498.75, 286.62), "04-dificil-a-reverso", "track"),
    (1, (141.59, 286.62, 320.17, 536.07), "05-dificil-b-anverso", "track"),
    (1, (320.17, 286.62, 498.75, 536.07), "05-dificil-b-reverso", "track"),
    (1, (141.59, 536.07, 320.17, 785.52), "06-extremo-anverso", "track"),
    (1, (320.17, 536.07, 498.75, 785.52), "06-extremo-reverso", "track"),
    (0, (409.26, 37.17, 587.84, 286.62), "07-reglas", "plain"),
    (0, (409.26, 287.12, 587.84, 536.57), "08-creditos", "plain"),
]

LEEME = """Pistas de Dominancia en español — archivos para imprenta

Cada PNG es una cara de carta a 300 ppp.
El corte final es 63 × 88 mm, el mismo tamaño que las cartas medianas del juego.
Alrededor hay 3 mm de sangrado: la imagen mide 69 × 94 mm (815 × 1110 px).
Ese margen se corta en la imprenta. No lo recortes antes de enviar el archivo.

Orden de las caras
01 Introducción, anverso y reverso
02 Estándar A, anverso y reverso
03 Estándar B, anverso y reverso
04 Difícil A, anverso y reverso
05 Difícil B, anverso y reverso
06 Extremo, anverso y reverso
07 Reglas
08 Créditos

Las pistas van a doble cara: el anverso y el reverso de cada número son la misma carta.
Reglas y créditos no tienen reverso en la hoja original. Pide impresión a una cara,
o un reverso liso oscuro si la imprenta solo trabaja a doble cara.

Qué pedir
Cartulina de 300 a 330 g, acabado mate o con textura de lino, tamaño póker 63 × 88 mm.
Pide una prueba de una carta antes de imprimir el juego completo.
Si la imprenta pide otro sangrado, usa estos mismos PNG: el arte original llega a unos 5 mm.

La carpeta al-corte trae las mismas caras sin sangrado, por si la imprenta lo añade ella.
El PDF tiene una cara por página, a 69 × 94 mm, sin marcas de corte.

Traducción no oficial para uso personal. El material original pertenece a
Brotherwise Games y Dragonsteel Entertainment.
"""


def px_rect(box: tuple[float, float, float, float]) -> fitz.Rect:
    return fitz.Rect(*box)


def rgb_array(doc: fitz.Document, xref: int) -> np.ndarray:
    pix = fitz.Pixmap(doc, xref)
    if pix.colorspace is not None and pix.colorspace.n == 4:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    if pix.alpha:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    return arr[:, :, :3].copy()


def mask_array(doc: fitz.Document, xref: int) -> np.ndarray:
    pix = fitz.Pixmap(doc, xref)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    return arr[:, :, 0].copy()


def page_array(page: fitz.Page) -> np.ndarray:
    zoom = DPI / 72
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    return arr[:, :, :3].copy()


def bilinear(image: np.ndarray, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    height, width = image.shape[:2]
    x = np.clip(xs, 0, width - 1)
    y = np.clip(ys, 0, height - 1)
    x0 = np.floor(x).astype(np.int32)
    y0 = np.floor(y).astype(np.int32)
    x1 = np.clip(x0 + 1, 0, width - 1)
    y1 = np.clip(y0 + 1, 0, height - 1)
    wx = (x - x0)[..., None]
    wy = (y - y0)[..., None]
    top = image[y0, x0] * (1 - wx) + image[y0, x1] * wx
    bot = image[y1, x0] * (1 - wx) + image[y1, x1] * wx
    return top * (1 - wy) + bot * wy


def sample_image(image: np.ndarray, bbox: fitz.Rect, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    u = (xs - bbox.x0) / bbox.width * image.shape[1] - 0.5
    v = (ys - bbox.y0) / bbox.height * image.shape[0] - 0.5
    return bilinear(image.astype(np.float32), u, v)


def sample_mask(mask: np.ndarray, bbox: fitz.Rect, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    u = (xs - bbox.x0) / bbox.width * mask.shape[1] - 0.5
    v = (ys - bbox.y0) / bbox.height * mask.shape[0] - 0.5
    sampled = bilinear(mask.astype(np.float32)[:, :, None], u, v)[:, :, 0]
    inside = (xs >= bbox.x0) & (xs <= bbox.x1) & (ys >= bbox.y0) & (ys <= bbox.y1)
    return np.where(inside, sampled / 255.0, 0.0)


def sample_page(page: np.ndarray, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    zoom = DPI / 72
    return bilinear(page.astype(np.float32), xs * zoom - 0.5, ys * zoom - 0.5)


def is_guide(rgb: np.ndarray) -> np.ndarray:
    red, green, blue = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (red > 200) & (green > 180) & (blue < 90) & (red > blue + 80)


def placements(page: fitz.Page, height: int) -> list[fitz.Rect]:
    found = []
    for info in page.get_image_info(xrefs=True):
        if info.get("width") == 862 and info.get("height") == height:
            found.append(fitz.Rect(info["bbox"]))
    return found


def covering(boxes: list[fitz.Rect], trim: fitz.Rect, *, header: bool = False) -> fitz.Rect:
    cx = (trim.x0 + trim.x1) / 2
    cy = (trim.y0 + trim.y1) / 2
    for box in boxes:
        if not (box.x0 <= cx <= box.x1):
            continue
        if header:
            if abs(box.y0 - (trim.y0 - 9)) < 4:
                return box
        elif box.y0 <= cy <= box.y1:
            return box
    raise RuntimeError(f"No hay arte que cubra {trim}")


def body_color(page: np.ndarray, trim: fitz.Rect) -> np.ndarray:
    # A point inside the left margin, below the header, is the dark card body.
    x = trim.x0 + 2.2 * PT_PER_MM
    y = trim.y0 + 42 * PT_PER_MM
    zoom = DPI / 72
    px = int(round(x * zoom))
    py = int(round(y * zoom))
    patch = page[py - 2 : py + 3, px - 2 : px + 3].reshape(-1, 3)
    return np.median(patch, axis=0)


def render_face(
    page: np.ndarray,
    trim: fitz.Rect,
    kind: str,
    background: np.ndarray | None,
    background_box: fitz.Rect | None,
    header: np.ndarray,
    header_mask: np.ndarray,
    header_box: fitz.Rect,
) -> np.ndarray:
    origin_x = trim.x0 - BLEED_PT
    origin_y = trim.y0 - BLEED_PT
    width_pt = (TRIM_W_MM + 2 * BLEED_MM) * PT_PER_MM
    height_pt = (TRIM_H_MM + 2 * BLEED_MM) * PT_PER_MM
    xs = origin_x + (np.arange(FULL_W) + 0.5) * width_pt / FULL_W
    ys = origin_y + (np.arange(FULL_H) + 0.5) * height_pt / FULL_H
    grid_x, grid_y = np.meshgrid(xs, ys)

    if kind == "track":
        assert background is not None and background_box is not None
        art = sample_image(background, background_box, grid_x, grid_y)
    else:
        art = np.broadcast_to(body_color(page, trim), (FULL_H, FULL_W, 3)).astype(np.float32).copy()

    alpha = sample_mask(header_mask, header_box, grid_x, grid_y)[..., None]
    header_rgb = sample_image(header, header_box, grid_x, grid_y)
    art = art * (1 - alpha) + header_rgb * alpha

    sheet = sample_page(page, grid_x, grid_y)
    inside = (
        (grid_x >= trim.x0)
        & (grid_x <= trim.x1)
        & (grid_y >= trim.y0)
        & (grid_y <= trim.y1)
    )
    use_sheet = inside & ~is_guide(sheet)
    out = np.where(use_sheet[..., None], sheet, art)
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def save_png(path: Path, rgb: np.ndarray) -> None:
    pix = fitz.Pixmap(fitz.csRGB, rgb.shape[1], rgb.shape[0], rgb.tobytes(), False)
    pix.set_dpi(DPI, DPI)
    pix.save(path)


def trim_crop(face: np.ndarray) -> np.ndarray:
    # Center the 63 × 88 mm cut inside the 69 × 94 mm bleed canvas.
    left = (FULL_W - TRIM_W) // 2
    top = (FULL_H - TRIM_H) // 2
    return face[top : top + TRIM_H, left : left + TRIM_W]


def write_pdf(paths: list[Path]) -> None:
    doc = fitz.open()
    width = (TRIM_W_MM + 2 * BLEED_MM) * PT_PER_MM
    height = (TRIM_H_MM + 2 * BLEED_MM) * PT_PER_MM
    for path in paths:
        page = doc.new_page(width=width, height=height)
        page.insert_image(page.rect, filename=str(path))
    doc.save(PDF_PATH, deflate=True, garbage=4)
    doc.close()


def main() -> None:
    if not PDF.exists():
        raise SystemExit(f"Falta {PDF}")
    doc = fitz.open(PDF)
    bleed_dir = OUT_DIR / "con-sangrado"
    trim_dir = OUT_DIR / "al-corte"
    bleed_dir.mkdir(parents=True, exist_ok=True)
    trim_dir.mkdir(parents=True, exist_ok=True)

    backgrounds = {xref: rgb_array(doc, xref) for xref in (385,)}
    headers = {xref: rgb_array(doc, xref) for xref in (390, 393)}
    masks = {390: mask_array(doc, 391), 393: mask_array(doc, 394)}
    pages = {index: page_array(doc[index]) for index in range(doc.page_count)}
    bg_boxes = {index: placements(doc[index], 1157) for index in range(doc.page_count)}
    header_boxes = {index: placements(doc[index], 488) for index in range(doc.page_count)}

    bleed_paths: list[Path] = []
    for page_index, box, name, kind in CARDS:
        trim = px_rect(box)
        header_box = covering(header_boxes[page_index], trim, header=True)
        header_xref = 390 if kind == "track" else 393
        background = None
        background_box = None
        if kind == "track":
            background_box = covering(bg_boxes[page_index], trim)
            background = backgrounds[385]
        face = render_face(
            pages[page_index],
            trim,
            kind,
            background,
            background_box,
            headers[header_xref],
            masks[header_xref],
            header_box,
        )
        bleed_path = bleed_dir / f"{name}.png"
        save_png(bleed_path, face)
        save_png(trim_dir / f"{name}.png", trim_crop(face))
        bleed_paths.append(bleed_path)
        print(f"{name}: {face.shape[1]}×{face.shape[0]}")

    write_pdf(bleed_paths)
    readme = OUT_DIR / "LEEME.txt"
    readme.write_text(LEEME, encoding="utf-8")

    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.write(readme, "LEEME.txt")
        archive.write(PDF_PATH, PDF_PATH.name)
        for folder in (bleed_dir, trim_dir):
            for path in sorted(folder.glob("*.png")):
                archive.write(path, f"{folder.name}/{path.name}")
    print(f"ZIP: {ZIP_PATH}")


if __name__ == "__main__":
    main()
