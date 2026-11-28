#!/usr/bin/env python3
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

STORIES = [
    ("EU summit fails",
     "€45bn Ukraine loan and 2028-34 budget unresolved after 12+ hours; 24 of 27 back it, Czechia, Slovakia, Hungary out."),
    ("Russia fires 155 drones at Ukraine overnight",
     "110 downed, 27 sites hit, 1 killed in Zaporizhzhia; energy and rail hit in 9 regions."),
    ("Zelensky warns of a new mass Russian strike",
     "Trump says he urged Putin in China to pull back."),
    ("Kyiv hit by ballistic missiles overnight",
     "7 wounded, a shopping centre hit."),
    ("Ukraine drones hit Russian targets",
     "A Krasnodar oil refinery, Transneft tanks in Bashkortostan and Marinovka airfield."),
    ("Ukraine naval drones hit ships",
     "Corvette Merkury and cargo ship Angara hit off Libya; Sparta II hit in the Baltic."),
    ("Houthi strike on Aramco's Jazan refinery",
     "1 Nepali worker killed; Brent about $97.71."),
    ("Drone attack in Kuwait",
     "2 Italian technicians killed; Italy and Kuwait blame Iran, which denies it."),
    ("Tanker incidents in Strait of Hormuz",
     "Incidents raise energy-supply fears."),
    ("Hackers breach US Air Force Cloud One",
     "Military data at risk."),
    ("Thanksgiving storm cuts power",
     "~940,000 out at peak, 500,000+ still out Friday morning; 440+ flights cancelled."),
    ("Storm floods New Jersey shore streets",
     "Macy's parade postponed."),
    ("Spain votes Sunday in snap election",
     "Sanchez seeks to keep 8 years in power; housing is the top issue."),
    ("Vox may be kingmaker in Spain",
     "A PM needs 176 votes."),
    ("New Zealand parliament deadlocked 65-65",
     "Luxon coalition one seat short of a majority."),
    ("Gaza strikes kill 10",
     "Senior Hamas official Khaled Abu Nada among those killed."),
    ("Russia passes record defence budget",
     "$609bn defence budget approved."),
    ("North Korea halts some military aid to Russia",
     "Halted aid includes KN-23 missiles and shells."),
    ("Britain to supply Ukraine long-range drones",
     "About 1,000 drones worth £260m."),
    ("Russian sabotage in Europe up 16%",
     "Increase in the year to September, IISS finds."),
    ("Drone incidents over Latvia and Estonia",
     "Reports renew NATO flank fears."),
    ("Canada's top court rules on Quebec ban",
     "Religious-symbol ban for public workers largely upheld."),
    ("Argentina bans central bank printing",
     "Bank barred from printing money to fund government spending."),
    ("Norse Atlantic suspends all flights",
     "Travellers stranded; airline warns of bankruptcy over fuel costs."),
    ("Paris court orders Depardieu rape trial",
     "Gerard Depardieu, 77, to stand trial over the 2018 rape of Charlotte Arnould; he denies it."),
    ("Schiphol seizes 26 endangered turtles",
     "Critically endangered turtles taped in a suitcase bound for Hong Kong."),
    ("At least 8 migrants found dead on boat",
     "Boat found near Spain's Canary Islands."),
    ("Record migrant arrivals in Canary Islands",
     "2,100+ migrants arrive in Spain's Canary Islands in 24 hours."),
    ("Thanksgiving lunch in Doral sickens 18",
     "Suspected food poisoning."),
    ("Sanchez expects a left-wing majority",
     "He says so before Sunday's vote."),
    ("Eagles beat Cowboys on Thanksgiving",
     "Philadelphia wins 39-38."),
    ("Israeli parliament advances inquiry bill",
     "Bill would create an Oct 7 attack inquiry commission."),
    ("Puigdemont says he will return to Spain",
     "Return planned for 12 December after a court closes his case."),
    ("EU transfers €7.9bn to Kyiv",
     "Largest single Ukraine Facility payout; €1bn more military aid approved."),
    ("Ukraine halts electricity exports",
     "Exports halted after the drone strikes on its grid."),
    ("EU budget talks collapse",
     "Germany and the 'frugals' walk out; a deal is pushed to December."),
    ("Trump-Putin talks in China",
     "Talks focus on pulling back military aggression in Europe."),
    ("North Korea rejects Trump's overtures",
     "Tensions mount."),
    ("US tariff disputes continue",
     "Disputes continue to shape the year-end economic outlook."),
    ("Flu surge pressures US emergency services",
     "Pressure increases after the storm."),
]

W = H = 1024
PAPER = "#f7f3e8"
NAVY = "#10233f"
RED = "#b3202c"
BLUE = "#e1eaf0"
RULE = "#bbc0bd"
MUTED = "#536073"

assert len(STORIES) == 40


def find_font(filename):
    for root, dirs, files in os.walk("/usr/share/fonts"):
        dirs.sort()
        if filename in files:
            return os.path.join(root, filename)
    raise RuntimeError("Required font not found: " + filename)


REGULAR = find_font("DejaVuSans.ttf")
BOLD = find_font("DejaVuSans-Bold.ttf")


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REGULAR, size)


im = Image.new("RGB", (W, H), PAPER)
draw = ImageDraw.Draw(im)

f_title = font(11, True)
f_body = font(9)
f_number = font(11, True)
f_small = font(8)
f_tiny = font(7)


def put(x, y, text, face, fill=NAVY):
    draw.text((round(x), round(y)), text, font=face, fill=fill,
              anchor="lt")


def wrap(text, face, width):
    estimate = max(1, int(width / max(1, face.getlength("n"))))
    while True:
        lines = textwrap.wrap(
            text, width=estimate, break_long_words=False,
            break_on_hyphens=False
        ) or [""]
        if all(face.getlength(line) <= width for line in lines):
            return lines
        estimate -= 1
        if estimate < 1:
            raise RuntimeError("Text cannot fit the available width")


def lines_at(x, y, lines, face, leading, fill=NAVY):
    for line in lines:
        put(x, y, line, face, fill)
        y += leading
    return y


# Masthead: 0-110.
draw.rectangle((0, 0, 1023, 109), fill=NAVY)
put(25, 15, "THE WORLD — FRIDAY 27 NOVEMBER 2026", font(29, True), PAPER)
draw.line((25, 58, 999, 58), fill="#657387", width=1)
put(26, 70, "WORLD BRIEFING", font(18, True), PAPER)
put(272, 75, "40 STORIES  /  EUROPE • MIDDLE EAST • AMERICAS • PACIFIC",
    font(11), PAPER)
draw.rectangle((0, 105, 1023, 109), fill=RED)

# Lead band: 110-210.
put(25, 120, "01  /  EUROPE", font(10, True), RED)
put(25, 137, STORIES[0][0].upper(), font(29, True))
lead_lines = wrap(STORIES[0][1], font(12), 735)
lines_at(25, 174, lead_lines, font(12), 15)

draw.rectangle((795, 125, 998, 194), outline=NAVY, width=2)
draw.rectangle((795, 125, 998, 146), fill=NAVY)
put(809, 131, "DATE CHECK: 27 NOV 2026", font(10, True), PAPER)
put(810, 155, "FRIDAY", font(18, True))
put(810, 179, "27 NOVEMBER 2026  /  UTC", font(8), MUTED)
draw.line((24, 207, 999, 207), fill=NAVY, width=2)

# Abstract world map: 210-280.
draw.rectangle((24, 212, 640, 276), fill=BLUE)
put(32, 216, "WORLD LOCATOR", font(8, True))

# These intentionally simplified, rounded blobs are a locator illustration.
for bounds in [
    (82, 230, 168, 251), (117, 240, 185, 258),
    (161, 251, 184, 272), (191, 220, 216, 229),
    (287, 229, 337, 242), (310, 239, 345, 270),
    (329, 226, 446, 248), (391, 240, 458, 258),
    (468, 252, 510, 269), (540, 259, 553, 272),
]:
    draw.rounded_rectangle(bounds, radius=8, fill=NAVY)

locations = [
    ("Washington", 142, 243, 86, 258),
    ("Madrid", 293, 243, 257, 260),
    ("Brussels", 308, 234, 260, 216),
    ("Kyiv", 333, 234, 345, 216),
    ("Gaza", 334, 249, 349, 246),
    ("Riyadh/Jazan", 358, 256, 377, 263),
    ("Kuwait", 367, 247, 385, 237),
    ("Wellington", 548, 268, 559, 259),
]
for label, x, y, tx, ty in locations:
    draw.line((x, y, tx + 3, ty + 4), fill=RED, width=1)
    draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill=RED)
    tw = draw.textlength(label, font=f_tiny)
    draw.rectangle((tx - 1, ty - 1, tx + tw + 1, ty + 8), fill=BLUE)
    put(tx, ty, label, f_tiny)

# UTC timeline, with six explicitly dated ticks and the 23h endpoint.
tx0, tx1 = 663, 991
put(tx0, 214, "27 NOV 2026  /  UTC", font(8, True))
line_y = 237
draw.line((tx0, line_y, tx1, line_y), fill=NAVY, width=1)
for hour in (0, 4, 8, 12, 16, 20, 23):
    x = tx0 + (tx1 - tx0) * hour / 23
    draw.line((x, line_y - 3, x, line_y + 4), fill=RED, width=1)
    label = f"{hour:02d}"
    lx = min(tx1 - 11, max(tx0, x - 5))
    put(lx, 226, label, f_tiny)
    if hour != 23:
        put(lx - 2, 243, "27/11", font(6), MUTED)

# Event captions identify stories without assigning unprovided event times.
put(tx0, 254, "EU summit ends  •  Drones over Kyiv  •  Storm peaks", f_tiny)
put(tx0, 265, "NZ count final  •  Spain polls Sun", f_tiny)
draw.line((24, 279, 999, 279), fill=NAVY, width=2)

# Stories 02-39: 38 blocks arranged in three newspaper columns.
column_edges = [(24, 338), (355, 669), (686, 1000)]
groups = [list(range(1, 14)), list(range(14, 27)), list(range(27, 39))]
draw.line((346, 288, 346, 950), fill=RULE, width=1)
draw.line((678, 288, 678, 950), fill=RULE, width=1)

for (left, right), indices in zip(column_edges, groups):
    prepared = []
    text_x = left + 28
    available_width = right - text_x - 3
    for index in indices:
        title, body = STORIES[index]
        title_lines = wrap(title, f_title, available_width)
        body_lines = wrap(body, f_body, available_width)
        height = len(title_lines) * 13 + 2 + len(body_lines) * 11
        prepared.append((index, title_lines, body_lines, height))

    top, bottom = 288, 950
    total_text = sum(item[3] for item in prepared)
    gap = (bottom - top - total_text) / (len(prepared) - 1)
    assert gap >= 2, "Story text exceeds column height"
    y = float(top)

    for position, (index, title_lines, body_lines, height) in enumerate(prepared):
        put(left, y + 1, f"{index + 1:02d}", f_number, RED)
        body_y = lines_at(text_x, y, title_lines, f_title, 13) + 2
        lines_at(text_x, body_y, body_lines, f_body, 11)
        y += height
        if position < len(prepared) - 1:
            rule_y = y + gap / 2
            draw.line((left, round(rule_y), right, round(rule_y)),
                      fill=RULE, width=1)
            y += gap

# ALSO strip: story 40.
draw.rectangle((0, 960, 1023, 989), fill=NAVY)
draw.rectangle((24, 965, 80, 984), fill=RED)
put(31, 969, "ALSO", font(11, True), PAPER)
put(94, 969, "40", font(11, True), "#e8a0a5")
also_title, also_body = STORIES[39]
put(121, 968, also_title, font(12, True), PAPER)
put(488, 970, also_body, font(10), PAPER)

# Sources footer: 990-1024.
put(25, 998, "SOURCES", font(9, True), RED)
put(91, 998, "AP  •  Reuters  •  BBC  •  Al Jazeera  •  Kyiv Post",
    font(10))
put(737, 999, "27 NOV 2026  /  WORLD BRIEFING", font(9, True))
draw.line((24, 1017, 999, 1017), fill=RULE, width=1)

# A small, flat palette keeps the newspaper comfortably below 1 MiB.
output = im.quantize(colors=48, method=Image.Quantize.MEDIANCUT,
                     dither=Image.Dither.NONE)
output.save("entry.png", format="PNG", optimize=True)
size = os.path.getsize("entry.png")
width, height = output.size
assert width == 1024 and height == 1024
assert size < 1048576, f"PNG exceeds 1 MiB: {size} bytes"
print(f"entry.png: {size} bytes, {width}x{height}")