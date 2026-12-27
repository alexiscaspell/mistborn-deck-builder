#!/usr/bin/env python3
"""Traduce el print-and-play oficial conservando ilustraciones y diseño."""

from __future__ import annotations

import urllib.request
from pathlib import Path

import pymupdf as fitz

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("/tmp/mistborn/dominance.pdf")
SOURCE_URL = (
    "https://static1.squarespace.com/static/6508a57d4f618044bb0f8544/"
    "t/689b4933d3c9451e2514ac1d/1755007283284/Dominance+Track+Print+and+Play.pdf"
)
OUT_PDF = ROOT / "public" / "pistas-dominancia-es.pdf"
CARD_DIR = ROOT / "public" / "cartas"
ZOOM = 6

FONT_REG = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
FONT_TITLE = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"

# Visible card size on the sheet, derived from the official art bleed.
CARD_W = 178.58
CARD_H = 249.45

TRACKS = {
    "INTRO": {
        "title": "INTRODUCCIÓN",
        "front": [
            "Sin efecto.",
            "Cada jugador aviva un metal o recibe {3}.",
            "Cada jugador recibe {3}.",
            "El jugador con más salud recibe {4}.",
            "Cada jugador debe derrotar un Aliado de su elección.",
            "El jugador con menos salud recibe {3}.",
            "Cada jugador puede recibir {4}. Si lo hace, roba 2 cartas.",
        ],
        "back": [
            "Derrota el Aliado de mayor coste de cada jugador.",
            "Cada jugador puede avivar cualquier número de metales y luego recibe {1} por cada metal que no esté avivado.",
            "El jugador con más salud recibe {6}.",
            "Los jugadores reciben {daño} colectivo igual al número de jugadores multiplicado por 4.",
            "Por cada Aliado que tenga, cada jugador debe derrotar ese Aliado o recibir {3}.",
            "Cada jugador recibe {5} y luego gana una ficha de Atium.",
            "¡Las brumas se alzan! Cada jugador refresca todos sus metales.",
            "Cada jugador recibe {7}. La Dominancia adicional inflige {10} a cada jugador.",
        ],
    },
    "STANDARD A": {
        "title": "ESTÁNDAR A",
        "front": [
            "Sin efecto.",
            "Cada jugador aviva un metal o recibe {3}.",
            "Cada jugador recibe {4}.",
            "Cada jugador debe avivar un metal o derrotar un Aliado. Completa este efecto dos veces.",
            "El jugador activo debe avivar un metal o robar otra carta del Lord Legislador.",
            "Cada jugador puede recibir {3}. Si lo hace, puede refrescar hasta 2 metales.",
            "Cada jugador obtiene 2 cartas al azar del mazo del mercado, se queda con una y elimina la otra. Recibe {daño} igual al doble del coste de la carta que se quedó.",
        ],
        "back": [
            "Por cada Adversario delante de un jugador, ese jugador debe avivar un metal o derrotar un Aliado.",
            "Cada jugador recibe {3} por cada uno de sus metales avivados.",
            "En orden de turno, cada jugador debe poner una carta de Financiación eliminada encima de su mazo o recibir {3}.",
            "Cada jugador roba 2 cartas y luego descarta 2 cartas.",
            "El jugador activo debe avivar 2 metales o robar otra carta del Lord Legislador.",
            "Cada jugador recibe {3} por cada uno de sus metales avivados.",
            "¡Las brumas se alzan! Cada jugador refresca todos sus metales y puede eliminar una carta de su pila de descarte.",
            "Cada jugador recibe {10}. La Dominancia adicional inflige {10} a cada jugador.",
        ],
    },
    "STANDARD B": {
        "title": "ESTÁNDAR B",
        "front": [
            "Sin efecto.",
            "Cada jugador aviva un metal o recibe {3}.",
            "Cada jugador recibe {4}.",
            "Cada jugador recibe {3} por cada Adversario que tenga delante.",
            "Retira todos los cubos negros de los escudos de los Adversarios.",
            "Cada jugador puede recibir {3}. Si lo hace, gana 2 boxings.",
            "Cada jugador derrota un Aliado por cada Adversario que tenga delante.",
        ],
        "back": [
            "Derrota el Aliado de mayor coste de cada jugador.",
            "En orden de turno, cada jugador debe elegir un Adversario derrotado, si es posible, y ponerlo en juego delante de él.",
            "Cada jugador recibe {6}.",
            "Cada jugador recibe {3} por cada Adversario que tenga delante.",
            "Cada jugador roba 2 cartas y luego descarta 2 cartas.",
            "Retira todos los cubos negros de los escudos de los Adversarios.",
            "¡Las brumas se alzan! Cada jugador refresca todos sus metales y gana una ficha de Atium.",
            "Cada jugador recibe {5}. La Dominancia adicional inflige {10} a cada jugador.",
        ],
    },
    "HARD A": {
        "title": "DIFÍCIL A",
        "front": [
            "Sin efecto.",
            "Cada jugador aviva un metal o recibe {4}.",
            "Cada jugador recibe {5}.",
            "Cada jugador debe avivar un metal o derrotar un Aliado. Completa este efecto dos veces.",
            "El jugador activo debe avivar 2 metales o robar otra carta del Lord Legislador.",
            "Cada jugador puede recibir {6}. Si lo hace, puede refrescar hasta 2 metales.",
            "Cada jugador obtiene 2 cartas al azar del mazo del mercado y luego recibe {daño} igual al doble del coste de la carta más cara.",
        ],
        "back": [
            "Por cada Adversario que tenga un jugador, debe avivar un metal o derrotar un Aliado.",
            "Cada jugador recibe {3} por cada uno de sus metales avivados.",
            "En orden de turno, cada jugador debe poner 2 cartas de Financiación eliminadas encima de su mazo, o recibir {6}.",
            "Cada jugador roba 1 carta y luego descarta 2 cartas.",
            "Cada jugador debe avivar 2 metales o descartar la carta más cara de su mano.",
            "Cada jugador recibe {3} por cada uno de sus metales avivados.",
            "¡Las brumas se alzan! Cada jugador refresca todos sus metales y puede eliminar cualquier número de cartas de su mano; luego roba hasta volver a tener 5 cartas.",
            "Cada jugador recibe {10}. La Dominancia adicional inflige {10} a cada jugador.",
        ],
    },
    "HARD B": {
        "title": "DIFÍCIL B",
        "front": [
            "Sin efecto.",
            "Cada jugador aviva un metal o recibe {4}.",
            "Cada jugador recibe {5}.",
            "Cada jugador recibe {4} por cada Adversario que tenga delante.",
            "Retira todos los cubos negros de los escudos de los Adversarios.",
            "Cada jugador puede recibir {6}. Si lo hace, gana 3 boxings.",
            "Cada jugador recibe {3} y derrota un Aliado por cada Adversario que tenga delante.",
        ],
        "back": [
            "En orden de turno, cada jugador debe elegir un Adversario derrotado, si es posible, y ponerlo en juego delante de él.",
            "Retira todos los cubos negros de los escudos de los Adversarios.",
            "Derrota el Aliado de mayor coste de cada jugador. Cada jugador recibe {6}.",
            "Cada jugador recibe {4} por cada escudo descubierto de los Adversarios que tenga delante.",
            "Cada jugador roba 2 cartas y luego descarta 3 cartas.",
            "En orden de turno, cada jugador debe elegir un Adversario derrotado, si es posible, y ponerlo en juego delante de él.",
            "¡Las brumas se alzan! Cada jugador refresca todos sus metales o derrota hasta 2 Adversarios que tenga delante.",
            "Cada jugador recibe {10}. La Dominancia adicional inflige {10} a cada jugador.",
        ],
    },
    "EXTREME": {
        "title": "EXTREMO",
        "front": [
            "Cada jugador recibe {2}.",
            "Cada jugador recibe {3} y debe derrotar un Aliado de su elección.",
            "Cada jugador recibe {3}.",
            "Cada jugador debe recibir {4} y derrotar un Aliado de su elección.",
            "Cada jugador recibe {4}.",
            "Cada jugador recibe {5}.",
            "Cada jugador debe recibir {5} y derrotar un Aliado de su elección.",
        ],
        "back": [
            "Cada jugador recibe {6}.",
            "Cada jugador recibe {6}.",
            "Cada jugador debe recibir {7} y derrotar un Aliado de su elección.",
            "Cada jugador recibe {7}.",
            "Cada jugador recibe {8}.",
            "Cada jugador debe recibir {8} y derrotar un Aliado de su elección.",
            "¡Las brumas se alzan! Todos los jugadores derrotados pueden volver a la vida con 16 de salud.",
            "Cada jugador recibe {10}. La Dominancia adicional inflige {15} a cada jugador.",
        ],
    },
}

RULES_TITLE = "REGLAS"
RULES_BLOCKS = [
    ("h", "Uso de las nuevas pistas de Dominancia:"),
    (
        "p",
        "Sustituye la pista de Dominancia de Nacidos de la Bruma: El juego de creación de mazos por cualquiera de estas pistas, según el nivel de dificultad que quieras. El mazo de Adversarios y Edictos del Lord Legislador no cambia.",
    ),
    ("h", "Reglas cooperativas opcionales para 3-4 jugadores:"),
    (
        "p",
        "Para una partida más sencilla con 3-4 jugadores, se pueden usar estas reglas:",
    ),
    (
        "p",
        "1. La primera vez que se vacíe el mazo del Lord Legislador, barájalo y recórrelo otra vez. La partida se pierde la segunda vez que el mazo se vacíe y haya que robar una carta.",
    ),
    (
        "p",
        "2. Cuando un jugador cure cualquier cantidad de salud, puede repartir esa curación entre él y los demás jugadores como quiera.",
    ),
    (
        "p",
        "3. Durante la preparación, todos colocan su cubo de entrenamiento en el tercer espacio de su pista. En su primer turno, avanzan a su segundo {llama} espacio.",
    ),
]

CREDITS_TITLE = "CRÉDITOS"


def ensure_source() -> None:
    if SOURCE.exists() and SOURCE.stat().st_size > 1000:
        return
    SOURCE.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(SOURCE_URL, SOURCE)


def spans_of(page: fitz.Page) -> list[dict]:
    found = []
    for block in page.get_text("dict")["blocks"]:
        if block.get("type") != 0:
            continue
        for line in block["lines"]:
            for span in line["spans"]:
                found.append(span)
    return found


def icons_of(page: fitz.Page) -> list[fitz.Rect]:
    rects = []
    for image in page.get_image_info(xrefs=True):
        if image["width"] <= 100:
            rects.append(fitz.Rect(image["bbox"]))
    return rects


def is_x_marker(span: dict) -> bool:
    return span["text"].startswith("X=")


def card_box(title_span: dict) -> fitz.Rect:
    cx = (title_span["bbox"][0] + title_span["bbox"][2]) / 2
    # Title sits in the metal arch, a little above the vertical midpoint of the header.
    top = title_span["bbox"][1] - 17.2
    return fitz.Rect(cx - CARD_W / 2, top, cx + CARD_W / 2, top + CARD_H)


def inside(rect: fitz.Rect, box: fitz.Rect, pad: float = 1.5) -> bool:
    cx = (rect.x0 + rect.x1) / 2
    cy = (rect.y0 + rect.y1) / 2
    return box.x0 - pad <= cx <= box.x1 + pad and box.y0 - pad <= cy <= box.y1 + pad


def cluster_rows(items: list[tuple[float, float, fitz.Rect]]) -> list[list[fitz.Rect]]:
    items = sorted(items, key=lambda item: item[0])
    rows: list[list[fitz.Rect]] = []
    centers: list[float] = []
    for y0, y1, rect in items:
        cy = (y0 + y1) / 2
        if rows and abs(cy - centers[-1]) < 13:
            rows[-1].append(rect)
            centers[-1] = (centers[-1] + cy) / 2
        else:
            rows.append([rect])
            centers.append(cy)
    return rows


def pixmap_pixel(pix: fitz.Pixmap, x: int, y: int) -> tuple[int, int, int]:
    x = min(max(x, 0), pix.width - 1)
    y = min(max(y, 0), pix.height - 1)
    value = pix.pixel(x, y)
    return value[0], value[1], value[2]


def inpaint(pix: fitz.Pixmap, mask: bytearray) -> None:
    width, height = pix.width, pix.height
    # Pull each covered pixel from the nearest uncovered neighbor so the row texture stays.
    for y in range(height):
        row = y * width
        for x in range(width):
            if not mask[row + x]:
                continue
            chosen = None
            for radius in range(1, 18):
                for dx, dy in (
                    (-radius, 0),
                    (radius, 0),
                    (0, -radius),
                    (0, radius),
                    (-radius, -radius),
                    (radius, radius),
                ):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < width and 0 <= ny < height and not mask[ny * width + nx]:
                        chosen = (nx, ny)
                        break
                if chosen:
                    break
            if chosen is None:
                continue
            pix.set_pixel(x, y, pixmap_pixel(pix, chosen[0], chosen[1]))


def mark_rect(mask: bytearray, width: int, height: int, rect: fitz.Rect, zoom: int, pad: float) -> fitz.Rect:
    grown = fitz.Rect(rect.x0 - pad, rect.y0 - pad, rect.x1 + pad, rect.y1 + pad)
    x0 = max(0, int(grown.x0 * zoom))
    y0 = max(0, int(grown.y0 * zoom))
    x1 = min(width, int(grown.x1 * zoom) + 1)
    y1 = min(height, int(grown.y1 * zoom) + 1)
    for y in range(y0, y1):
        start = y * width
        for x in range(x0, x1):
            mask[start + x] = 1
    return grown


def crop_icon(page: fitz.Page, rect: fitz.Rect, zoom: int) -> fitz.Pixmap:
    clip = fitz.Rect(rect.x0 - 0.3, rect.y0 - 0.3, rect.x1 + 0.3, rect.y1 + 0.3)
    return page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip, alpha=False)


def transparent_icon(page: fitz.Page, rect: fitz.Rect, zoom: int) -> bytes:
    """Crop an icon and drop the row-colored rectangle around it."""
    pix = crop_icon(page, rect, zoom)
    width, height, channels = pix.width, pix.height, pix.n
    samples = pix.samples
    corners = []
    for x, y in ((0, 0), (width - 1, 0), (0, height - 1), (width - 1, height - 1)):
        start = (y * width + x) * channels
        corners.append(samples[start : start + 3])
    bg = tuple(sum(corner[i] for corner in corners) // 4 for i in range(3))
    rgba = bytearray(width * height * 4)
    for y in range(height):
        for x in range(width):
            src = (y * width + x) * channels
            dst = (y * width + x) * 4
            red, green, blue = samples[src], samples[src + 1], samples[src + 2]
            distance = abs(red - bg[0]) + abs(green - bg[1]) + abs(blue - bg[2])
            alpha = 0 if distance < 36 else 255 if distance > 70 else int((distance - 36) * 255 / 34)
            rgba[dst : dst + 4] = bytes((red, green, blue, alpha))
    return fitz.Pixmap(fitz.csRGB, width, height, bytes(rgba), True).tobytes("png")


def collect_icon_bank(doc: fitz.Document) -> dict[str, bytes]:
    bank: dict[str, bytes] = {}
    for page in doc:
        spans = spans_of(page)
        numbers = [
            span
            for span in spans
            if span["font"].startswith("S&S") and span["size"] < 10 and span["color"] == 16777215
        ]
        for rect in icons_of(page):
            label = None
            for span in numbers:
                if fitz.Rect(span["bbox"]).intersects(rect + (-1, -1, 2, 2)):
                    label = span["text"].strip()
                    break
            if label is None:
                # Single-digit values are painted into the icon; match by nearby dark/white digit later.
                label = nearest_digit(spans, rect)
            if label is None and rect.width < 9.2:
                label = "cube"
            if label is None:
                label = "daño"
            if label not in bank:
                bank[label] = transparent_icon(page, rect, ZOOM)
    missing = [key for key in ("1", "2", "3", "4", "5", "6", "7", "8", "10", "15", "daño", "cube") if key not in bank]
    if missing:
        raise SystemExit(f"Faltan iconos: {missing} (tengo {sorted(bank)})")
    return bank


def nearest_digit(spans: list[dict], rect: fitz.Rect) -> str | None:
    best = None
    best_dist = 6
    for span in spans:
        text = span["text"].strip()
        if not text.isdigit():
            continue
        box = fitz.Rect(span["bbox"])
        if abs(((box.y0 + box.y1) / 2) - ((rect.y0 + rect.y1) / 2)) > 4:
            continue
        dist = abs(box.x0 - rect.x0)
        if dist < best_dist:
            best = text
            best_dist = dist
    return best


class Typesetter:
    def __init__(self) -> None:
        self.regular = fitz.Font(fontfile=FONT_REG)
        self.bold = fitz.Font(fontfile=FONT_BOLD)
        self.title = fitz.Font(fontfile=FONT_TITLE)

    def width(self, text: str, size: float, bold: bool = False) -> float:
        font = self.bold if bold else self.regular
        return font.text_length(text, size)


def tokenize(text: str) -> list[tuple[str, str]]:
    tokens: list[tuple[str, str]] = []
    buf = ""
    i = 0
    while i < len(text):
        if text[i] == "{":
            if buf:
                tokens.append(("text", buf))
                buf = ""
            end = text.index("}", i)
            tokens.append(("icon", text[i + 1 : end]))
            i = end + 1
            continue
        buf += text[i]
        i += 1
    if buf:
        tokens.append(("text", buf))
    return tokens


def wrap_tokens(
    setter: Typesetter,
    text: str,
    size: float,
    max_width: float,
    icon_w: float,
    bold: bool = False,
) -> list[list[tuple[str, str, float]]]:
    lines: list[list[tuple[str, str, float]]] = [[]]
    cursor = 0.0

    def add(kind: str, value: str, width: float) -> None:
        nonlocal cursor
        # A period after a damage icon must stay with that icon, never alone on the next line.
        glued = (
            kind == "text"
            and value[:1] in ".,;:!?"
            and bool(lines[-1])
            and lines[-1][-1][0] == "icon"
        )
        if glued and cursor + width > max_width and len(lines[-1]) > 1:
            icon = lines[-1].pop()
            lines.append([icon])
            cursor = icon[2]
        elif not glued and cursor + width > max_width and lines[-1]:
            lines.append([])
            cursor = 0.0
        lines[-1].append((kind, value, width))
        cursor += width

    for kind, value in tokenize(text):
        if kind == "icon":
            add("icon", value, icon_w)
            continue
        words = value.split(" ")
        for index, word in enumerate(words):
            piece = word if index == len(words) - 1 else word + " "
            if piece == "":
                continue
            add("text", piece, setter.width(piece, size, bold=bold))
    return [line for line in lines if line]


def draw_fitted(
    page: fitz.Page,
    setter: Typesetter,
    text: str,
    box: fitz.Rect,
    icons: dict[str, bytes],
    size: float = 6.7,
    bold: bool = False,
    align: str = "left",
) -> None:
    icon_w = 11.2
    icon_h = 10.4
    has_icon = "{" in text
    chosen = None
    while size >= 4.7:
        lines = wrap_tokens(setter, text, size, box.width, icon_w, bold=bold)
        line_h = max(size + 1.55, icon_h + 0.2) if has_icon or any(
            kind == "icon" for line in lines for kind, _, _ in line
        ) else size + 1.4
        if len(lines) * line_h <= box.height + 0.3:
            chosen = (lines, line_h, size)
            break
        size -= 0.15
    if chosen is None:
        lines = wrap_tokens(setter, text, 4.7, box.width, icon_w, bold=bold)
        line_h = max(5.6, (box.height - 0.2) / max(1, len(lines)))
        chosen = (lines, line_h, 4.7)
    lines, line_h, size = chosen
    total_h = len(lines) * line_h
    y = box.y0 + max(0, (box.height - total_h) / 2) + size
    fontname = "es-bold" if bold else "es-reg"
    fontfile = FONT_BOLD if bold else FONT_REG
    for line in lines:
        line_w = sum(item[2] for item in line)
        x = box.x0 if align == "left" else box.x0 + max(0, (box.width - line_w) / 2)
        # Draw each text run as one string so spaces keep the bold font's own advance.
        run = ""
        run_x = x
        for kind, value, width in line:
            if kind == "text":
                if not run:
                    run_x = x
                run += value
                x += width
                continue
            if run:
                page.insert_text(
                    (run_x, y),
                    run,
                    fontname=fontname,
                    fontfile=fontfile,
                    fontsize=size,
                    color=(1, 1, 1),
                )
                run = ""
            icon_rect = fitz.Rect(x + 0.4, y - icon_h + 1.6, x + 0.4 + icon_w - 0.8, y + 1.6)
            page.insert_image(icon_rect, stream=icons[value], keep_proportion=True)
            x += width
        if run:
            page.insert_text(
                (run_x, y),
                run,
                fontname=fontname,
                fontfile=fontfile,
                fontsize=size,
                color=(1, 1, 1),
            )
        y += line_h


def draw_centered_title(page: fitz.Page, text: str, anchor: fitz.Rect, size: float) -> None:
    font = fitz.Font(fontfile=FONT_TITLE)
    use = size
    while use > 6.5 and font.text_length(text, use) > anchor.width:
        use -= 0.2
    width = font.text_length(text, use)
    x = anchor.x0 + (anchor.width - width) / 2
    # Baseline sits on the original title baseline.
    page.insert_text(
        (x, anchor.y1 - 2.2),
        text,
        fontname="es-title",
        fontfile=FONT_TITLE,
        fontsize=use,
        color=(1, 1, 1),
    )


def translate_page(page: fitz.Page, icons: dict[str, bytes], setter: Typesetter) -> list[tuple[str, fitz.Rect]]:
    spans = spans_of(page)
    icon_rects = icons_of(page)
    titles = [
        span
        for span in spans
        if span["font"].startswith("Majesty") and span["size"] > 9 and span["color"] == 16777215
    ]
    cards: list[tuple[str, fitz.Rect]] = []
    marker_shots: list[tuple[fitz.Rect, bytes]] = []

    # Pair duplicate titles (front/back share a name). Occurrence order is left-to-right, top-to-bottom.
    titles = sorted(titles, key=lambda span: (round(span["bbox"][1], 0), span["bbox"][0]))

    # English lines sometimes run under the X= badge. Snapshot the badge, erase the
    # whole line, then stamp the badge back so no leftover letters remain.
    seen_markers: set[tuple[float, float, float, float]] = set()
    for span in spans:
        if not is_x_marker(span) or span["color"] != 16777215:
            continue
        rect = fitz.Rect(span["bbox"])
        key = (round(rect.x0, 1), round(rect.y0, 1), round(rect.x1, 1), round(rect.y1, 1))
        if key in seen_markers:
            continue
        seen_markers.add(key)
        clip = rect + (-0.6, -0.4, 0.8, 0.5)
        shot = page.get_pixmap(matrix=fitz.Matrix(6, 6), clip=clip, alpha=False)
        marker_shots.append((clip, shot.tobytes("png")))

    for title in titles:
        name = title["text"].strip()
        box = card_box(title)
        cards.append((name, box))
        for span in spans:
            rect = fitz.Rect(span["bbox"])
            if inside(rect, box):
                page.add_redact_annot(rect + (-0.4, -0.3, 0.4, 0.3), fill=False)
    # Titles and footers are white text over a dark vector shadow wider than the
    # letters. X= badges keep their own shadow: those rectangles are stamped back.
    shadow_rects: list[fitz.Rect] = []
    for drawing in page.get_drawings():
        if drawing["type"] != "f" or not drawing.get("fill"):
            continue
        fill = drawing["fill"]
        rect = fitz.Rect(drawing["rect"])
        if fill[0] > 0.22 or rect.height < 9 or rect.height > 14.5 or rect.width < 30:
            continue
        if any(inside(rect, card_box(title), pad=2) for title in titles):
            shadow_rects.append(rect)
    # Erase the English letters first. A second pass is required: mixing hundreds
    # of text redactions with the shadow shapes leaves the dark English ghost.
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE)
    for rect in shadow_rects:
        page.add_redact_annot(rect + (-1.1, -0.8, 1.1, 0.8), fill=False)
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED)

    # Hide the original damage icons with the row color sampled beside them.
    sample = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
    for rect in icon_rects:
        if rect.width < 9.2:
            continue  # training cube stays on the rules card
        sx = max(0, int((rect.x0 - 3) * 2))
        sy = max(0, int(((rect.y0 + rect.y1) / 2) * 2))
        rgb = sample.pixel(min(sx, sample.width - 1), min(sy, sample.height - 1))
        color = (rgb[0] / 255, rgb[1] / 255, rgb[2] / 255)
        page.draw_rect(rect + (-0.3, -0.3, 0.3, 0.3), color=color, fill=color, width=0)

    # Redraw Spanish text card by card.
    seen = {}
    for title in titles:
        name = title["text"].strip()
        box = card_box(title)
        seen[name] = seen.get(name, 0) + 1
        side = "front" if seen[name] == 1 else "back"
        card_spans = [span for span in spans if inside(fitz.Rect(span["bbox"]), box) and not is_x_marker(span)]
        card_icons = [rect for rect in icon_rects if inside(rect, box)]
        x_spans = [span for span in spans if inside(fitz.Rect(span["bbox"]), box) and is_x_marker(span)]

        title_anchor = fitz.Rect(box.x0 + 28, title["bbox"][1], box.x1 - 28, title["bbox"][3])
        if name in TRACKS:
            draw_centered_title(page, TRACKS[name]["title"], title_anchor, 8.4)
            paint_track(page, setter, icons, box, card_spans, card_icons, x_spans, TRACKS[name][side])
        elif name == "RULES":
            draw_centered_title(page, RULES_TITLE, title_anchor, 10)
            paint_rules(page, setter, icons, box, icon_rects)
        elif name == "CREDITS":
            draw_centered_title(page, CREDITS_TITLE, title_anchor, 10)
            paint_credits(page, setter, box, card_spans)

    for clip, shot in marker_shots:
        page.insert_image(clip, stream=shot, keep_proportion=False)

    return cards


def paint_track(
    page: fitz.Page,
    setter: Typesetter,
    icons: dict[str, bytes],
    box: fitz.Rect,
    card_spans: list[dict],
    card_icons: list[fitz.Rect],
    x_spans: list[dict],
    rows: list[str],
) -> None:
    footer_spans = [
        span
        for span in card_spans
        if "FLIP" in span["text"] or "REVERSE" in span["text"] or "REVEAL" in span["text"]
    ]
    body_spans = [span for span in card_spans if span not in footer_spans and span["size"] < 9]
    items = []
    for span in body_spans:
        rect = fitz.Rect(span["bbox"])
        items.append((rect.y0, rect.y1, rect))
    for rect in card_icons:
        items.append((rect.y0, rect.y1, rect))
    grouped = cluster_rows(items)
    if len(grouped) != len(rows):
        raise SystemExit(f"Filas detectadas {len(grouped)} pero el texto tiene {len(rows)} en {box}")

    text_left = box.x0 + 11.2
    text_right = box.x1 - 10.5
    # Keep each Spanish effect inside its own band. The metal rules sit near the
    # midpoint between neighbouring original lines, so stop short of that line.
    centers = [
        (min(rect.y0 for rect in rects) + max(rect.y1 for rect in rects)) / 2
        for rects in grouped
    ]
    footer_top = min((span["bbox"][1] for span in footer_spans), default=None)
    for index, rects in enumerate(grouped):
        if index == 0:
            y0 = min(rect.y0 for rect in rects) - 3.2
        else:
            y0 = (centers[index - 1] + centers[index]) / 2 + 1.5
        if index + 1 < len(grouped):
            y1 = (centers[index] + centers[index + 1]) / 2 - 1.5
        elif footer_top is not None:
            y1 = footer_top - 2.4
        else:
            y1 = box.y1 - 5.2
        right = text_right
        row_mid = (y0 + y1) / 2
        for marker in x_spans:
            marker_box = fitz.Rect(marker["bbox"])
            if marker_box.y0 - 4 <= row_mid <= marker_box.y1 + 4:
                right = min(right, marker_box.x0 - 3.2)
        draw_fitted(page, setter, rows[index], fitz.Rect(text_left, y0, right, y1), icons)

    if footer_spans:
        top = min(span["bbox"][1] for span in footer_spans) - 1.5
        bottom = max(span["bbox"][3] for span in footer_spans) + 2.2
        footer = fitz.Rect(box.x0 + 8, top, box.x1 - 8, bottom)
        draw_fitted(
            page,
            setter,
            "VOLTEA ESTA CARTA",
            fitz.Rect(footer.x0, footer.y0, footer.x1, footer.y0 + 11.5),
            icons,
            size=7.4,
            bold=True,
            align="center",
        )
        draw_fitted(
            page,
            setter,
            "Y REVELA LA FILA SUPERIOR DEL REVERSO",
            fitz.Rect(footer.x0, footer.y0 + 10.4, footer.x1, footer.y1 + 1.5),
            icons,
            size=5.6,
            bold=True,
            align="center",
        )


def paint_rules(
    page: fitz.Page,
    setter: Typesetter,
    icons: dict[str, bytes],
    box: fitz.Rect,
    icon_rects: list[fitz.Rect],
) -> None:
    area = fitz.Rect(box.x0 + 14, box.y0 + 52, box.x1 - 14, box.y1 - 12)
    cube = next((rect for rect in icon_rects if rect.width < 9.2 and inside(rect, box)), None)
    cube_png = None
    if cube:
        cube_png = transparent_icon(page, cube, 6)
        # The icon is reprinted inline; cover the original spot so it does not sit alone at the foot.
        page.draw_rect(cube + (-0.6, -0.5, 0.6, 0.6), color=(0.02, 0.02, 0.02), fill=(0.02, 0.02, 0.02))

    y = area.y0
    icon_w = 9.4
    for index, (kind, text) in enumerate(RULES_BLOCKS):
        if kind == "h":
            size = 6.6
            while size > 5.2 and setter.width(text, size, bold=True) > area.width:
                size -= 0.1
            block = fitz.Rect(area.x0, y, area.x1, y + 14)
            draw_fitted(page, setter, text, block, icons, size=size, bold=True, align="center")
            y += 15.2
            continue

        size = 5.85
        line_h = 7.55
        # The opening paragraph is centered on the original card; the rules stay left aligned.
        align = "center" if index == 1 else "left"
        tokens = text.replace("{llama}", " {llama} ").split()
        cursor = 0
        while cursor < len(tokens):
            line: list[str] = []
            while cursor < len(tokens):
                candidate = line + [tokens[cursor]]
                if line and rules_line_width(setter, candidate, size, icon_w) > area.width:
                    break
                line.append(tokens[cursor])
                cursor += 1
            draw_rules_line(page, setter, line, area, y, size, align, cube_png, icon_w)
            y += line_h
        y += 3.4


def rules_line_width(setter: Typesetter, tokens: list[str], size: float, icon_w: float) -> float:
    width = 0.0
    started = False
    run: list[str] = []

    def flush() -> None:
        nonlocal width, started, run
        if not run:
            return
        if started:
            width += setter.width(" ", size)
        width += setter.width(" ".join(run), size)
        started = True
        run = []

    for token in tokens:
        if token == "{llama}":
            flush()
            if started:
                width += setter.width(" ", size)
            width += icon_w
            started = True
        else:
            run.append(token)
    flush()
    return width


def draw_rules_line(
    page: fitz.Page,
    setter: Typesetter,
    tokens: list[str],
    area: fitz.Rect,
    y: float,
    size: float,
    align: str,
    cube_png: bytes | None,
    icon_w: float,
) -> None:
    width = rules_line_width(setter, tokens, size, icon_w)
    x = area.x0 + (area.width - width) / 2 if align == "center" else area.x0
    baseline = y + size
    started = False
    run: list[str] = []
    space = setter.width(" ", size)

    def flush() -> None:
        nonlocal x, started, run
        if not run:
            return
        if started:
            x += space
        text = " ".join(run)
        page.insert_text(
            (x, baseline),
            text,
            fontname="es-reg",
            fontfile=FONT_REG,
            fontsize=size,
            color=(1, 1, 1),
        )
        x += setter.width(text, size)
        started = True
        run = []

    for token in tokens:
        if token == "{llama}":
            flush()
            if started:
                x += space
            if cube_png:
                icon_rect = fitz.Rect(x, baseline - icon_w + 1.0, x + icon_w, baseline + 1.2)
                page.insert_image(icon_rect, stream=cube_png, keep_proportion=True)
            x += icon_w
            started = True
        else:
            run.append(token)
    flush()


def paint_credits(page: fitz.Page, setter: Typesetter, box: fitz.Rect, card_spans: list[dict]) -> None:
    # The original sheet paints a dark duplicate under the white letters.
    body = [span for span in card_spans if span["size"] < 9 and span["color"] == 16777215]
    if not body:
        return
    ordered = sorted(body, key=lambda span: (round(span["bbox"][1], 1), span["bbox"][0]))
    lines: list[tuple[float, str]] = []
    current_y = None
    current = ""
    baseline = 0.0
    for span in ordered:
        y = round(span["bbox"][1], 1)
        if current_y is None or abs(y - current_y) < 1.2:
            current += span["text"]
            current_y = y if current_y is None else current_y
            baseline = span["bbox"][3]
        else:
            lines.append((baseline, current.strip()))
            current = span["text"]
            current_y = y
            baseline = span["bbox"][3]
    if current.strip():
        lines.append((baseline, current.strip()))

    for baseline, line in lines:
        line = line.replace("Designer:", "Diseño:").replace("Development Lead:", "Desarrollo:")
        line = line.replace("Playtesters:", "Pruebas de juego:")
        size = 4.5
        while size > 3.6 and setter.width(line, size) > box.width - 18:
            size -= 0.1
        width = setter.width(line, size)
        x = box.x0 + (box.width - width) / 2
        page.insert_text(
            (x, baseline - 0.6),
            line,
            fontname="es-reg",
            fontfile=FONT_REG,
            fontsize=size,
            color=(1, 1, 1),
        )


def export_cards(doc: fitz.Document) -> None:
    CARD_DIR.mkdir(parents=True, exist_ok=True)
    names = {
        "INTRO": "intro",
        "STANDARD A": "estandar-a",
        "STANDARD B": "estandar-b",
        "HARD A": "dificil-a",
        "HARD B": "dificil-b",
        "EXTREME": "extremo",
        "RULES": "reglas",
        "CREDITS": "creditos",
    }
    seen: dict[str, int] = {}
    for page in doc:
        titles = [
            span
            for span in spans_of(page)
            if span["font"].startswith("Majesty") and span["size"] > 9 and span["color"] == 16777215
        ]
        # After translation the title font is Noto, so crop from known geometry stored before redraw.
        _ = titles
    # Cards are exported by the caller using boxes captured before titles changed.
    _ = names
    _ = seen


def main() -> None:
    ensure_source()
    source = fitz.open(SOURCE)
    icons = collect_icon_bank(source)
    setter = Typesetter()
    out = fitz.open()
    exported: list[tuple[str, int, fitz.Rect]] = []

    for page_index, src_page in enumerate(source):
        # Work on a copy so the icon bank stays based on the untouched original.
        page_doc = fitz.open()
        page_doc.insert_pdf(source, from_page=page_index, to_page=page_index)
        page = page_doc[0]
        cards = translate_page(page, icons, setter)
        out.insert_pdf(page_doc)
        for name, box in cards:
            exported.append((name, page_index, box))
        page_doc.close()

    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    out.save(OUT_PDF, deflate=True, garbage=4)
    out.close()

    rendered = fitz.open(OUT_PDF)
    CARD_DIR.mkdir(parents=True, exist_ok=True)
    slug = {
        "INTRO": "intro",
        "STANDARD A": "estandar-a",
        "STANDARD B": "estandar-b",
        "HARD A": "dificil-a",
        "HARD B": "dificil-b",
        "EXTREME": "extremo",
        "RULES": "reglas",
        "CREDITS": "creditos",
    }
    seen: dict[str, int] = {}
    # Recompute boxes from the ORIGINAL titles, because translated titles use another font.
    original = fitz.open(SOURCE)
    for page_index, page in enumerate(original):
        titles = [
            span
            for span in spans_of(page)
            if span["font"].startswith("Majesty") and span["size"] > 9 and span["color"] == 16777215
        ]
        titles = sorted(titles, key=lambda span: (round(span["bbox"][1], 0), span["bbox"][0]))
        for title in titles:
            name = title["text"].strip()
            seen[name] = seen.get(name, 0) + 1
            side = "front" if seen[name] == 1 or name in {"RULES", "CREDITS"} else "back"
            if name in {"RULES", "CREDITS"}:
                filename = f"{slug[name]}.png"
            else:
                filename = f"{slug[name]}-{side}.png"
            box = card_box(title)
            # Cards sit edge to edge; inset the crop so the neighboring card never shows.
            crop = fitz.Rect(box.x0 + 0.6, box.y0 + 0.4, box.x1 - 0.6, box.y1 - 0.4)
            pix = rendered[page_index].get_pixmap(matrix=fitz.Matrix(4.2, 4.2), clip=crop, alpha=False)
            pix.save(CARD_DIR / filename)
    print(f"PDF: {OUT_PDF}")
    print(f"Cartas: {CARD_DIR}")


if __name__ == "__main__":
    main()
