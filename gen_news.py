"""Draw the 27 November 2026 world-news front page from STORIES.md."""

from datetime import date
from math import ceil, cos, pi, sin
from pathlib import Path
import re

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
SIZE = 1024
SCALE = 2
LEFT, RIGHT = 24, 1000
PAPER = "#ffffff"
INK = "#161616"
GREY = "#4d4d4d"
RULE = "#c1c1c1"
BLUE = "#234f85"
RED = "#ae2028"

ART_INK = "#1d2b36"
ART_SHADE = "#354b5a"
ART_SLATE = "#5c7989"
ART_MIST = "#a8bbc1"
ART_LIGHT = "#dce7e8"
ART_CREAM = "#f5eee0"
ART_OCHRE = "#dfb477"
ART_CLAY = "#ab7059"

SERIF = "noto/NotoSerifDisplay-Bold.ttf"
SANS = "noto/NotoSansDisplay-Regular.ttf"
BOLD = "noto/NotoSansDisplay-Bold.ttf"
LIB_SERIF = "liberation/LiberationSerif-Regular.ttf"
LIB_BOLD = "liberation/LiberationSerif-Bold.ttf"
CONDENSED = "noto/NotoSansDisplay-ExtraCondensed.ttf"


def face(file, size):
    return ImageFont.truetype("/usr/share/fonts/truetype/" + file, round(size * SCALE))


def length(text, font):
    return font.getlength(text) / SCALE


def height(text, font):
    return ceil(font.getbbox(text, anchor="lt")[3] / SCALE)


def wrap(text, font, width):
    lines = []
    line = ""
    for word in text.split(" "):
        candidate = f"{line} {word}" if line else word
        if line and length(candidate, font) > width:
            lines.append(line)
            line = word
        else:
            line = candidate
    return [*lines, line]


class Page:
    def __init__(self):
        self.image = Image.new("RGB", (SIZE * SCALE, SIZE * SCALE), PAPER)
        self.draw = ImageDraw.Draw(self.image)

    def line(self, points, color=RULE, width=1):
        self.draw.line([round(value * SCALE) for value in points],
                       fill=color, width=max(1, round(width * SCALE)))

    def box(self, bounds, color=INK):
        self.draw.rectangle([round(value * SCALE) for value in bounds],
                            outline=color, width=SCALE)

    def dot(self, x, y, radius, color):
        self.draw.ellipse(tuple(round(v * SCALE) for v in
                                (x - radius, y - radius, x + radius, y + radius)),
                          fill=color)

    def text(self, x, y, text, font, color=INK, align="left"):
        left, _, right, bottom = font.getbbox(text, anchor="lt")
        ink_width = (right - left) / SCALE
        if align == "center":
            x -= ink_width / 2
        elif align == "right":
            x -= ink_width
        self.draw.text((round(x * SCALE) - left, round(y * SCALE)), text,
                       font=font, fill=color, anchor="lt")
        return y + ceil(bottom / SCALE)

    def fitted_line(self, x, y, text, font, width):
        left, _, right, bottom = font.getbbox(text, anchor="lt")
        target = round(width * SCALE)
        if right - left <= target:
            return self.text(x, y, text, font, GREY)
        mask = Image.new("L", (right - left, bottom))
        ImageDraw.Draw(mask).text((-left, 0), text, font=font, fill=255, anchor="lt")
        mask = mask.resize((target, bottom), Image.Resampling.LANCZOS)
        self.image.paste(GREY, (round(x * SCALE), round(y * SCALE)), mask)
        return y + ceil(bottom / SCALE)

    def scene(self, bounds, design, painter):
        x, y, width, height_px = bounds
        art = Illustration(design, (width * SCALE, height_px * SCALE))
        painter(art)
        self.image.paste(art.image, (x * SCALE, y * SCALE))
        self.box((x, y, x + width - 1 / SCALE, y + height_px - 1 / SCALE), ART_INK)


class Illustration:
    """Use a local drawing space so each panel clips its shapes at the frame."""

    def __init__(self, design, size):
        self.image = Image.new("RGB", size)
        self.draw = ImageDraw.Draw(self.image)
        self.sx = size[0] / design[0]
        self.sy = size[1] / design[1]

    def points(self, coords):
        return tuple(round(value * (self.sx, self.sy)[i % 2])
                     for i, value in enumerate(coords))

    def rect(self, bounds, color):
        self.draw.rectangle(self.points(bounds), fill=color)

    def oval(self, bounds, color):
        self.draw.ellipse(self.points(bounds), fill=color)

    def poly(self, coords, color):
        self.draw.polygon(self.points(coords), fill=color)

    def line(self, coords, color, width=1):
        self.draw.line(self.points(coords), fill=color, joint="curve",
                       width=max(1, round(width * self.sy)))


def summit(a):
    a.rect((0, 0, 960, 100), ART_CREAM)
    a.rect((0, 0, 960, 8), ART_SLATE)
    a.rect((0, 48, 960, 100), ART_MIST)
    for x in (40, 190, 340, 620, 770, 920):
        a.rect((x, 9, x + 2, 48), ART_MIST)
        a.line((x, 48, 480 + (x - 480) * 1.23, 100), ART_LIGHT)
    for x in (303, 657):
        a.line((x, 10, x, 48), ART_INK, 2)
        a.poly((x, 12, x + 38, 12, x + 34, 33, x, 33), ART_SLATE)
        for n in range(12):
            angle = n * pi / 6
            dx, dy = x + 17 + 7 * cos(angle), 22 + 7 * sin(angle)
            a.oval((dx - 0.9, dy - 0.9, dx + 0.9, dy + 0.9), ART_OCHRE)
    a.oval((190, 44, 770, 111), ART_INK)
    a.oval((190, 37, 770, 99), ART_CLAY)
    a.oval((218, 43, 742, 94), ART_OCHRE)
    a.oval((364, 53, 596, 84), ART_CLAY)
    for x, y, skin, suit in (
        (253, 41, ART_CLAY, ART_INK), (367, 30, ART_OCHRE, ART_INK),
        (568, 30, ART_CLAY, ART_INK), (704, 41, ART_OCHRE, ART_INK),
        (276, 82, ART_OCHRE, ART_INK), (688, 82, ART_CLAY, ART_INK),
    ):
        a.oval((x - 16, y - 9, x + 16, y + 9), suit)
        a.oval((x - 7, y - 14, x + 7, y - 1), skin)
        paper_y = y + (10 if y < 50 else -15)
        a.poly((x - 17, paper_y, x - 3, paper_y - 2, x + 5, paper_y + 3,
                x - 10, paper_y + 5), ART_CREAM)
    # The open chair is framed by the two flags and the ring of delegates.
    a.rect((459, 28, 501, 33), ART_INK)
    a.oval((449, 7, 511, 29), ART_INK)
    a.oval((455, 10, 505, 23), ART_CLAY)
    a.line((462, 24, 462, 37, 498, 37, 498, 24), ART_INK, 2)
    a.poly((463, 43, 491, 43, 498, 49, 468, 49), ART_CREAM)


def kyiv(a):
    a.rect((0, 0, 320, 64), ART_SHADE)
    a.rect((0, 35, 320, 64), ART_SLATE)
    for x, y in ((18, 12), (53, 6), (118, 16), (144, 8), (265, 10), (302, 21)):
        a.oval((x, y, x + 1, y + 1), ART_MIST)
    for x, y, w in ((0, 50, 35), (29, 43, 21), (46, 53, 33), (78, 41, 18),
                     (92, 49, 40), (128, 53, 34), (161, 44, 18), (179, 49, 25),
                     (204, 46, 19), (223, 53, 30), (249, 40, 25), (273, 47, 47)):
        a.rect((x, y, x + w, 64), ART_INK)
        for window in range(x + 4, x + w - 2, 8):
            a.rect((window, y + 4, window + 1, y + 6), ART_OCHRE)
    a.poly((86, 41, 92, 38, 97, 41), ART_INK)
    a.line((91, 40, 91, 32), ART_INK)
    a.poly((44, 61, 202, 19, 49, 62), ART_MIST)
    a.line((46, 61, 202, 19), ART_LIGHT, 1.2)
    a.poly((161, 13, 190, 17, 200, 12, 211, 17, 246, 11, 250, 16,
            214, 23, 208, 28, 196, 27, 190, 23, 163, 18), ART_INK)
    a.oval((159, 11, 181, 13), ART_MIST)
    a.oval((229, 9, 253, 11), ART_MIST)


def storm(a):
    a.rect((0, 0, 320, 64), ART_MIST)
    a.rect((0, 45, 320, 64), ART_SLATE)
    for bounds in ((-20, -27, 133, 23), (31, -32, 205, 29), (128, -23, 284, 21),
                   (228, -33, 343, 25)):
        a.oval(bounds, ART_SHADE)
    a.poly((0, 61, 112, 49, 157, 49, 320, 63), ART_SHADE)
    a.line((122, 55, 160, 55), ART_OCHRE, 1)
    a.line((171, 59, 214, 59), ART_OCHRE, 1)
    for x in range(8, 330, 14):
        y = 28 + x % 9
        a.line((x, y, x - 5, y + 14), ART_LIGHT, 1)
        a.line((x + 6, y + 16, x + 3, y + 23), ART_MIST, 1)
    a.poly((30, 42, 52, 30, 73, 42), ART_INK)
    a.rect((36, 42, 68, 56), ART_SHADE)
    a.rect((50, 45, 57, 51), ART_OCHRE)
    a.line((104, 52, 104, 23), ART_INK, 4)
    a.line((94, 27, 114, 27), ART_INK, 3)
    a.line((100, 26, 124, 39, 155, 46, 184, 42, 202, 38), ART_INK, 1.2)
    a.line((107, 26, 130, 37, 156, 42, 179, 41, 204, 36), ART_INK, 1)
    a.line((184, 32, 263, 57), ART_INK, 5)
    a.line((198, 27, 193, 43), ART_INK, 4)
    a.line((253, 54, 263, 52, 260, 57, 272, 59), ART_OCHRE, 2)


def tanker(a):
    a.rect((0, 0, 320, 64), ART_LIGHT)
    a.poly((0, 29, 31, 21, 56, 26, 89, 17, 136, 30, 320, 30, 320, 64, 0, 64),
           ART_MIST)
    a.rect((0, 35, 320, 64), ART_SLATE)
    for y, offset in ((41, 0), (52, 13), (61, 6)):
        for x in range(-10 + offset, 330, 29):
            a.line((x, y, x + 8, y - 2, x + 18, y), ART_MIST, 1)
    a.poly((44, 38, 241, 38, 224, 52, 61, 52), ART_INK)
    a.poly((55, 47, 231, 47, 224, 52, 61, 52), ART_CLAY)
    a.rect((72, 25, 108, 38), ART_CREAM)
    a.rect((79, 20, 104, 25), ART_CREAM)
    a.rect((75, 28, 107, 30), ART_SHADE)
    a.rect((79, 17, 83, 24), ART_INK)
    a.line((101, 20, 101, 14, 108, 14), ART_INK, 1)
    a.line((116, 33, 223, 33), ART_SHADE, 2)
    for x in (117, 139, 161, 183, 205):
        a.rect((x, 33, x + 11, 38), ART_SLATE)
    a.line((58, 54, 45, 55, 25, 55, 12, 57), ART_LIGHT, 1)
    a.poly((276, 11, 299, 48, 253, 48), ART_INK)
    a.poly((276, 16, 294, 45, 258, 45), ART_OCHRE)
    a.rect((275, 26, 278, 36), ART_INK)
    a.oval((275, 39, 278, 42), ART_INK)


# Coastline silhouette sampled on an equirectangular grid (83°N to 58°S).
LAND = (
    "               #############                                    ",
    "          ## ##      #######                  #####             ",
    "  ###        ##   ##  ######        ##      ################    ",
    " ################  ##  ###  ##    ## ###########################",
    "    ############  ##    #         #  ########################   ",
    "   #    ######## ####          # ## #####################  #    ",
    "         #############        ## ########################  #    ",
    "          ###########           ########################        ",
    "          #########           ###  ####################  #      ",
    "          #########           ##  #  ################   #       ",
    "           #######            ####    ###############  ##       ",
    "           ##### #            ########## #############          ",
    "             ##              ######### ###  ##########          ",
    "              # #  #         #############   ## ###             ",
    "               ##            ###########     #   ##  #          ",
    "                  ###        ############        ##  #          ",
    "                  #####          ########           #           ",
    "                  #####          #######         # ###          ",
    "                 ########         #####           #    ##       ",
    "                  ########        #####             #     #     ",
    "                  #######         ##### #            ### #      ",
    "                   ######         ####  #           ######      ",
    "                   #####           ### #            #######     ",
    "                   ####            ###              #######     ",
    "                   ####            ##               ##  ###     ",
    "                   ###                                   #    # ",
    "                   ##                                         # ",
    "                  ###                                           ",
    "                   #                                            ",
    "                                                                ",
)

# Each city has geographic coordinates and an independent label position.
CITIES = (
    ("Washington", -77.04, 38.91, 355, 24, "left"),
    ("Brussels", 4.35, 50.85, 457, 6, "right"),
    ("Madrid", -3.70, 40.42, 473, 22, "right"),
    ("Moscow", 37.62, 55.75, 683, 4, "left"),
    ("Kyiv", 30.52, 50.45, 711, 17, "left"),
    ("Gaza", 34.47, 31.50, 732, 30, "left"),
    ("Karachi", 67.01, 24.86, 768, 44, "left"),
    ("Cairo", 31.24, 30.04, 471, 46, "right"),
    ("Jazan", 42.56, 16.89, 715, 59, "left"),
    ("Wellington", 174.78, -41.29, 949, 59, "right"),
)

REGIONS = (
    (
        ("European Union", (1, 2, 6, 7, 35)),
        ("Eastern Europe", (3, 4, 5, 9, 12)),
        ("Northern Europe", (10, 11, 40, 43)),
        ("Southern Europe", (36, 37)),
    ),
    (
        ("Gulf & Red Sea", (14, 15, 16, 17, 19, 20, 21, 22, 41)),
        ("Eastern Mediterranean", (18, 27)),
        ("Africa", (23, 24, 25, 26, 46)),
    ),
    (
        ("North America & Caribbean", (8, 13, 28, 29, 30, 31, 32, 33, 34)),
        ("Latin America", (44,)),
        ("East Asia", (39, 42, 45, 47)),
        ("Oceania", (38,)),
    ),
)


def read_source():
    source = (ROOT / "STORIES.md").read_text(encoding="utf-8")
    assert "Friday 27 November 2026" in source
    entries = re.findall(r"^([1-9]\d*)\. (.+) \| (.+)$", source, re.MULTILINE)
    assert [int(number) for number, _, _ in entries] == list(range(1, 48))
    stories = {int(number): (headline, body) for number, headline, body in entries}
    sections = dict(re.findall(r"^## (.+)\n([^\n]+)$", source, re.MULTILINE))
    timeline = sections["Timeline (UTC, approximate — keep)"].split(" · ")
    numbers = sections["By the numbers (all from the stories above — no new facts)"]
    return stories, timeline, numbers, sections["Sources footer"]


def masthead(page, edition):
    word = "THE WORLD"
    font = face(SERIF, 48)
    tracking = (SIZE * 0.47 - sum(length(char, font) for char in word)) / (len(word) - 1)
    x = SIZE * 0.265
    for char in word:
        if char != " ":
            page.text(x, 3, char, font)
        x += length(char, font) + tracking
    top_rule = 3 + height(word, font) + 4
    page.line((LEFT, top_rule, RIGHT, top_rule), INK)
    font = face(BOLD, 11)
    bottom = page.text(LEFT, top_rule + 5, edition, font)
    page.box((RIGHT - 94, top_rule + 3, RIGHT, bottom + 2))
    page.text(RIGHT - 47, top_rule + 5, "WORLD EDITION", font, align="center")
    end = bottom + 5
    page.line((LEFT, end, RIGHT, end), INK)
    return end


def lead(page, y, story):
    head, body = story
    x = LEFT + 14
    width = RIGHT - LEFT - 28
    top = y + 4
    y = page.text(SIZE / 2, top + 5, "THE EUROPEAN UNION  /  BRUSSELS",
                  face(BOLD, 10), GREY, "center")
    headline = face(SERIF, 37)
    rule_width = length(head, headline) / 6
    page.line((SIZE / 2 - rule_width / 2, y + 4, SIZE / 2 + rule_width / 2, y + 4),
              BLUE, 2)
    y += 9
    headline_lines = wrap(head, headline, width)
    assert len(headline_lines) <= 3
    for line in headline_lines:
        y = page.text(x, y, line, headline) + 4
    standfirst = face(LIB_SERIF, 18)
    standfirst_lines = wrap(body, standfirst, width)
    assert len(standfirst_lines) <= 3
    for line in standfirst_lines:
        y = page.text(x, y, line, standfirst) + 3
    y += 4
    scene_height = min(102, 250 - y - 8)
    assert scene_height >= 75
    page.scene((x, y, width, scene_height), (960, 100), summit)
    end = y + scene_height + 8
    page.box((LEFT, top, RIGHT, end))
    return end


def secondary(page, y):
    panels = (
        (kyiv, "LIVE  ·  04:00 UTC", RED, "Laser over Kyiv"),
        (storm, "UNITED STATES", GREY, "Thanksgiving storms"),
        (tanker, "ANALYSIS", GREY, "Tankers in Hormuz"),
    )
    width = (RIGHT - LEFT - 20) // 3
    caption_font = face(SERIF, 24)
    bottom = y
    for i, (painter, label, color, caption) in enumerate(panels):
        x = LEFT + i * (width + 10)
        page.scene((x, y + 6, width, 53), (320, 64), painter)
        label_end = page.text(x, y + 63, label, face(BOLD, 10), color)
        assert length(caption, caption_font) < width
        bottom = max(bottom, page.text(x, label_end + 3, caption, caption_font))
    return bottom + 3


def metrics(page, y, numbers):
    page.line((LEFT, y, RIGHT, y))
    font = face(BOLD, 12)
    y = page.text(LEFT, y + 5,
                  "47 STORIES · 11 REGIONS · 4 DRAWN SCENES · 1 MAP · 1 TIMELINE · 6 KEY NUMBERS",
                  font)
    y = page.text(LEFT, y + 5, "BY THE NUMBERS", font, BLUE)
    numbers_font = face(SANS, 13)
    page.text(LEFT + 132, y - height("BY THE NUMBERS", font), numbers, numbers_font)
    return y + 6


def map_strip(page, y):
    top, bottom = y + 2, y + 77
    frame = (LEFT, top, RIGHT, bottom)
    page.draw.rectangle(tuple(value * SCALE for value in frame), fill=ART_CREAM)
    assert len(LAND) == 30 and {len(row) for row in LAND} == {64}
    grid_x, grid_y = LEFT + 11, top + 5
    dx, dy = (RIGHT - LEFT - 22) / 63, 2.3
    for row, cells in enumerate(LAND):
        stagger = 1 / 16 if row % 2 else -1 / 16
        for col, cell in enumerate(cells):
            if cell == "#":
                # Fill each wide cell with evenly spaced round dots.
                for offset in (-3 / 8, -1 / 8, 1 / 8, 3 / 8):
                    page.dot(grid_x + (col + offset + stagger) * dx, grid_y + row * dy,
                             1.05, ART_SHADE)

    title_end = page.text(LEFT + 10, top + 42, "World map", face(SERIF, 19), ART_INK)
    page.dot(LEFT + 12, title_end + 8, 2.25, RED)
    legend_end = page.text(LEFT + 20, title_end + 4, "10 cities in the news",
                           face(SANS, 10), ART_INK)
    assert legend_end < bottom

    font = face(BOLD, 10)
    markers = []
    for city, lon, lat, label_x, offset_y, align in CITIES:
        x = grid_x + ((lon + 180) / 360 * 64 - 0.5) * dx
        point_y = grid_y + ((83 - lat) / 141 * 30 - 0.5) * dy
        label_y = top + offset_y
        edge = label_x + 5 if align == "right" else label_x - 5
        axis_y = label_y + height(city, font) / 2
        elbow = edge + 12 if align == "right" else edge - 12
        leader = (x, point_y, elbow, axis_y, edge, axis_y)
        page.line(leader, ART_CREAM, 2.5)
        page.line(leader, ART_SLATE, 0.75)
        markers.append((x, point_y))
    for city, _, _, label_x, offset_y, align in CITIES:
        label_y = top + offset_y
        left, _, right, _ = font.getbbox(city, anchor="lt")
        width = (right - left) / SCALE
        label_left = label_x - width if align == "right" else label_x
        backing = (label_left - 2, label_y - 1, label_left + width + 2,
                   label_y + height(city, font) + 1)
        page.draw.rectangle(tuple(round(value * SCALE) for value in backing),
                            fill=ART_CREAM)
        page.text(label_x, label_y, city, font, ART_INK, align)
    for x, point_y in markers:
        page.dot(x, point_y, 3.3, ART_CREAM)
        page.dot(x, point_y, 2.25, RED)
    page.box(frame, ART_INK)
    return bottom + 3


def story_columns(page, y, stories):
    width = (RIGHT - LEFT - 36) // 3
    section = face(SERIF, 15)
    headline = face(LIB_BOLD, 12)
    body = face(CONDENSED, 9.5)
    numeral = face(BOLD, 8)
    rendered = []
    bottoms = []

    def column_height(regions):
        total = 0
        for name, ids in regions:
            total += 8 + height(name, section)
            for key in ids:
                head, text = stories[key]
                total += height(head, headline) + height(text, body) + 2
        return total

    for i, regions in enumerate(REGIONS):
        x = LEFT + i * (width + 18)
        cursor = y
        # Distribute spare space between stories in shorter columns.
        count = sum(len(ids) for _, ids in regions)
        extra = max(0, min(2, (928 - y - column_height(regions)) // count))
        for name, ids in regions:
            page.line((x, cursor, x + width, cursor))
            cursor = page.text(x, cursor + 4, name, section) + 4
            for key in ids:
                head, text = stories[key]
                assert length(head, headline) <= width - 16, head
                page.text(x, cursor + 1, f"{len(rendered) + 1:02d}", numeral, GREY)
                cursor = page.text(x + 16, cursor, head, headline) + 1
                cursor = page.fitted_line(x + 16, cursor, text, body, width - 16) + 1 + extra
                rendered.append(key)
        bottoms.append(cursor)

    end = max(bottoms) + 2
    for i in (1, 2):
        gutter = LEFT + i * (width + 18) - 9
        page.line((gutter, y, gutter, end - 4), RULE, 0.75)
    assert sorted(rendered) == list(range(1, 48))
    assert sum(map(len, REGIONS)) == 11
    print(f"Stories drawn: {len(rendered)} across {sum(map(len, REGIONS))} regions")
    return end


def timeline_strip(page, y, events):
    assert len(events) == 6
    page.line((LEFT, y, RIGHT, y), INK)
    y = page.text(LEFT, y + 4, "UTC timeline", face(SERIF, 16))
    page.text(LEFT + 111, y - 9, "APPROXIMATE TIMES", face(BOLD, 9), GREY)
    axis = y + 8
    page.line((LEFT + 3, axis, RIGHT, axis), RULE)
    font, bold = face(SANS, 11), face(BOLD, 10)
    end = axis
    for i, event in enumerate(events):
        x = LEFT + 3 + i * ((RIGHT - LEFT) // 6)
        mark, description = event.split(" ", 1)
        assert length(description, font) < (RIGHT - LEFT) // 6
        page.dot(x, axis, 2.8, BLUE)
        under_time = page.text(x, axis + 5, mark, bold, BLUE)
        end = max(end, page.text(x, under_time + 2, description, font))
    return end + 5


def footer(page, y, edition, sources):
    page.line((LEFT, y, RIGHT, y))
    bold = face(BOLD, 9)
    end = page.text(LEFT + 6, y + 5, f"DATE CHECK · {edition} · UTC", bold)
    page.box((LEFT, y + 2, LEFT + 227, end + 3))
    page.text(LEFT + 242, y + 5, sources, face(SANS, 10), GREY)
    page.text(RIGHT, y + 5, "© 2026 The World", face(SANS, 10), GREY, "right")
    return end + 4


def main():
    news, timeline, numbers, sources = read_source()
    edition_date = date(2026, 11, 27)
    assert edition_date.weekday() == 4
    edition = "Friday 27 November 2026"
    page = Page()
    y = 0
    blocks = (
        ("Masthead and dateline", 64, lambda: masthead(page, edition)),
        ("Lead box", 250, lambda: lead(page, y, news[1])),
        ("Secondary scenes", 350, lambda: secondary(page, y)),
        ("Counts and numbers", 386, lambda: metrics(page, y, numbers)),
        ("World map", 466, lambda: map_strip(page, y)),
        ("Story columns", 930, lambda: story_columns(page, y, news)),
        ("UTC timeline", 985, lambda: timeline_strip(page, y, timeline)),
        ("Date check and sources", 1010, lambda: footer(page, y, edition, sources)),
    )
    for label, limit, render in blocks:
        end = render()
        print(f"{label}: final y={end} (limit {limit})")
        assert y < end <= limit <= 1010, label
        if limit == 1010:
            assert end <= 1010, "Page overflows"
        y = limit

    result = page.image.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    path = ROOT / "entry.png"
    result.save(path, format="PNG", optimize=True)
    assert result.size == (1024, 1024) and path.stat().st_size <= 1024 * 1024
    print(f"entry.png: {SIZE} × {SIZE}, {path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
