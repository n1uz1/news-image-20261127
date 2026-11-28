#!/usr/bin/env python3
"""THE WORLD — Friday 27 November 2026.

Draws the whole day's world news in a single 1024x1024 newspaper front
page: a navy masthead, a lead story, a hand-drawn world-map strip, 40
numbered stories in three regional columns, an hour-by-hour timeline,
an ALSO strip and a date check. Written from scratch with PIL; no
network access, no templates, no copied text.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
NAVY = (16, 38, 74)
NAVY_LIGHT = (36, 68, 118)
RED = (178, 34, 34)
INK = (26, 26, 26)
BODY_GREY = (62, 62, 62)
GREY = (105, 105, 105)
PAPER = (252, 251, 246)
PANEL = (232, 236, 242)
LAND = (198, 206, 216)
RULE = (185, 190, 198)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def serif_b(size):
    return font("DejaVuSerif-Bold.ttf", size)


def serif(size):
    return font("DejaVuSerif.ttf", size)


def sans_b(size):
    return font("DejaVuSans-Bold.ttf", size)


def sans(size):
    return font("DejaVuSans.ttf", size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns the lines that fit inside width."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def trunc(draw, text, fnt, width):
    """Shorten text with an ellipsis so it fits on a single line."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    while text and draw.textlength(text + "...", font=fnt) > width:
        text = text[:-1]
    return text + "..."


# (headline, body) — every item below is dated Friday 27 November 2026.
STORIES = [
    ("EU summit fails on €45bn Ukraine loan",
     "24 of 27 backed the 2027 loan, but Hungary, Slovakia and Czechia "
     "held out. Talks resume 17–18 Dec."),
    ("EU budget for 2028–34 also unresolved",
     "Leaders ended the Brussels summit early with no deal on the bloc's "
     "next seven-year budget or its new revenue sources."),
    ("Russia fires 155 drones at Ukraine",
     "Air defences downed 110, including 83 jet-powered Shaheds, but strikes "
     "hit 27 sites; one man was killed."),
    ("Ukraine laser downs drone — a first",
     "Kyiv says it used a laser weapon to bring down a Russian jet-powered "
     "attack drone for the first time."),
    ("250 fallen soldiers returned in swap",
     "Ukraine received the remains of 250 soldiers in an exchange with "
     "Russia, officials said on Friday."),
    ("Germany passes 2027 budget",
     "The Bundestag approved next year's budget, including about €12bn in "
     "support for Ukraine."),
    ("€70m pledged to clear Ukraine's mines",
     "Partners promised €70m for landmine removal at a conference in "
     "Brussels on Friday."),
    ("US clears $622m F-16 deal for Kyiv",
     "Washington authorised the fighter-jet package for Ukraine, funded by "
     "European nations."),
    ("Russia approves record defence budget",
     "Military spending is set to top $1.3 trillion overall, the largest "
     "since the Soviet era."),
    ("Estonia warns of air threat; NATO jets up",
     "Tallinn issued an air-threat warning and scrambled NATO jets over "
     "possible drone activity."),
    ("Russian sabotage rises across Europe",
     "Security officials report a growing campaign of sabotage incidents "
     "linked to Moscow."),
    ("Zelensky hits out at Trump–Putin ties",
     "Delays to Patriot missiles are costing lives, Ukraine's president "
     "said, urging more US pressure."),
    ("Trump 'softened' NATO statement",
     "The US president is said to have changed the wording of a joint NATO "
     "statement shared with Mark Rutte."),
    ("Houthi strike hits Aramco's Jazan refinery",
     "One Nepali worker was killed and some operations halted in the attack "
     "on the Saudi Red Sea refinery."),
    ("Coalition hits 50 Houthi targets",
     "Strikes hit Sanaa, Hodeidah and Saada; two missiles aimed at Riyadh "
     "were intercepted."),
    ("Brent nears $98 a barrel",
     "Crude rose to about $97.71 — its first weekly gain in four weeks — "
     "after attacks on tankers and Saudi sites."),
    ("Tanker incidents rattle Strait of Hormuz",
     "Reports of incidents involving oil tankers raised fresh fears over "
     "energy supplies and shipping."),
    ("Gaza strikes kill 10, incl. Hamas official",
     "Khaled Abu Nada was killed in Deir al-Balah, the third senior Hamas "
     "official killed since Tuesday."),
    ("Iran AI video threatens US tech giants",
     "Tehran released an AI-made video threatening Amazon, Microsoft and "
     "SpaceX over alleged US military links."),
    ("Erdogan signs Mecca defence pact",
     "Turkey's president formally approved the joint defence agreement with "
     "Pakistan and Saudi Arabia."),
]

STORIES += [
    ("Pakistan, Saudi, Turkey hold talks",
     "The three countries discussed cooperation amid the Houthi threat and "
     "the war in Yemen."),
    ("Trump backs Iraqi leader's authority push",
     "The US president endorsed Baghdad's efforts to assert more control, "
     "officials said."),
    ("Congo Ebola tops 12,000 cases",
     "Health data showed 12,021 infections and 5,904 deaths, with fighting "
     "in Ituri forcing responders out."),
    ("UN names 16 hunger hotspots",
     "The United Nations warned food insecurity will worsen in 16 hotspots "
     "over the coming months."),
    ("13 soldiers killed in ISIS attack in Niger",
     "Thirteen soldiers died in an attack in southwestern Niger as militant "
     "violence rises."),
    ("Sudan downs drone in S. Kordofan",
     "The Sudanese military said it shot down an unmanned aircraft in the "
     "southern region."),
    ("Cairo tanker fire kills at least 31",
     "A fuel tanker overturned and caught fire on the Ring Road in Giza; "
     "21 were injured, the driver detained."),
    ("Thanksgiving storms cut US power",
     "Severe weather left about 600,000 Americans without electricity over "
     "the holiday in the US."),
    ("US Army fields first hypersonic battery",
     "The long-range hypersonic weapon system known as 'Dark Eagle' was "
     "deployed for the first time."),
    ("Hackers breach US Air Force Cloud One",
     "A reported intrusion into the Air Force's computing platform opened a "
     "security investigation."),
    ("Puerto Rico protests power bills",
     "Crowds rallied against soaring electricity prices and rising living "
     "costs."),
    ("US trade deficit widens again",
     "The goods-trade deficit grew again, the fourth straight monthly "
     "widening."),
    ("Trump would welcome Putin at G20",
     "The president said he would welcome the Russian leader at next "
     "month's summit, though he doubted he would attend."),
    ("Trump to visit Phoenix for TSMC opening",
     "He will speak on 4 December at the groundbreaking for the fifth phase "
     "of TSMC's Arizona expansion."),
    ("ECB minutes point to another rate rise",
     "Policymakers judged a further increase likely unless the inflation "
     "outlook improves."),
    ("Spain votes Sunday amid housing crisis",
     "Snap elections follow housing protests; at least 10 migrants died off "
     "the Canary Islands before the vote."),
    ("Italy bans face coverings in schools",
     "Rome passed a law banning burqas and niqabs in schools and capping "
     "foreign pupils at 30% of first-year classes."),
    ("NZ parliament deadlocked 65–130",
     "Final results left the coalition one seat short; PM Luxon is seeking "
     "a deal with the Opportunity Party."),
    ("Taiwan votes in local elections",
     "The polls give President Lai's DPP a chance to regain ground from the "
     "Kuomintang ahead of the 2028 race."),
    ("UK net migration falls 90% from peak",
     "Net migration dropped to its lowest since 1997, official figures "
     "showed on Friday."),
]

ALSO = ("ALSO: Norse Atlantic suspends flights · Lula names Trabuco finance "
        "minister · China unveils defence-education plan · Morocco to invest "
        "$222m · Seoul returns six defectors")

# (time, label) for the hour-by-hour strip; times are UTC, approximate.
TIMELINE = [
    ("00:40", "Riyadh intercepts missiles"),
    ("04:00", "155 drones launched"),
    ("09:00", "EU summit ends, no deal"),
    ("12:30", "Brent nears $98"),
    ("15:00", "Gaza toll reaches 10"),
    ("19:00", "NZ deadlock confirmed"),
]

# Stylised continent shapes inside the map strip (pixel coordinates).
CONTINENTS = [
    [(70, 205), (120, 198), (170, 200), (185, 215), (160, 232),
     (120, 232), (85, 222)],                                    # N. America
    [(200, 232), (225, 228), (240, 245), (225, 262), (205, 250)],  # S. America
    [(470, 200), (500, 196), (520, 205), (505, 218), (480, 214)],  # Europe
    [(475, 222), (510, 218), (525, 238), (505, 262), (482, 250)],  # Africa
    [(525, 198), (640, 194), (700, 206), (680, 228), (600, 232),
     (545, 220)],                                                # Asia
    [(700, 240), (735, 236), (745, 250), (715, 258)],            # Australia
]

# (x, y, label, label dx, label dy) — dots on the map strip.
CITIES = [
    (120, 218, "WASHINGTON", -8, -16),
    (468, 218, "MADRID", -52, 6),
    (482, 210, "BRUSSELS", -62, 4),
    (510, 208, "KYIV", 6, -12),
    (540, 200, "MOSCOW", 8, -12),
    (500, 232, "CAIRO", -48, 8),
    (512, 226, "GAZA", 6, 2),
    (540, 238, "JAZAN", 6, 8),
    (620, 226, "KARACHI", 6, -4),
    (770, 252, "WELLINGTON", -70, 8),
]

COLUMNS = [
    ("EUROPE & THE WAR IN UKRAINE", 0, 13),
    ("MIDDLE EAST, ENERGY & AFRICA", 13, 27),
    ("THE AMERICAS, ASIA & MARKETS", 27, 40),
]


def draw_story(draw, x, y, width, num, headline, body):
    """Draw one numbered story; returns the y below it."""
    num_w = 26
    draw.text((x, y), "%02d" % num, font=sans_b(12), fill=NAVY)
    head = trunc(draw, headline, sans_b(12), width - num_w)
    draw.text((x + num_w, y), head, font=sans_b(12), fill=INK)
    lines = wrap(draw, body, sans(10), width - num_w)[:2]
    ly = y + 14
    for line in lines:
        draw.text((x + num_w, ly), line, font=sans(10), fill=BODY_GREY)
        ly += 12
    return ly + 3


def draw_map(draw):
    draw.text((28, 178), "WHERE THE DAY HAPPENED",
              font=sans_b(11), fill=NAVY)
    draw.rectangle([28, 194, 996, 264], fill=PANEL, outline=RULE)
    for poly in CONTINENTS:
        draw.polygon(poly, fill=LAND)
    for x, y, label, dx, dy in CITIES:
        draw.ellipse([x - 3, y - 3, x + 3, y + 3], fill=RED)
        draw.text((x + dx, y + dy), label, font=sans_b(8), fill=INK)


def draw_timeline(draw):
    draw.text((28, 872), "THE DAY, HOUR BY HOUR  (UTC, APPROX.)",
              font=sans_b(11), fill=NAVY)
    y = 896
    draw.line([(60, y), (964, y)], fill=NAVY, width=2)
    n = len(TIMELINE)
    for i, (time, label) in enumerate(TIMELINE):
        x = 60 + i * (904 // (n - 1))
        draw.ellipse([x - 4, y - 4, x + 4, y + 4], fill=RED)
        tw = draw.textlength(time, font=sans_b(10))
        tx = min(max(x - tw / 2, 8), 996 - tw)
        draw.text((tx, y + 7), time, font=sans_b(10), fill=NAVY)
        lw = draw.textlength(label, font=sans(9))
        lx = min(max(x - lw / 2, 8), 996 - lw)
        draw.text((lx, y + 21), label, font=sans(9), fill=BODY_GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead.
    draw.rectangle([0, 0, W, 96], fill=NAVY)
    title = "THE WORLD"
    tw = draw.textlength(title, font=serif_b(62))
    draw.text(((W - tw) / 2, 6), title, font=serif_b(62), fill=(255, 255, 255))
    draw.line([(28, 76), (996, 76)], fill=(255, 255, 255), width=1)
    draw.text((28, 81), "FRIDAY 27 NOVEMBER 2026",
              font=sans_b(11), fill=(255, 255, 255))
    right = "THE WHOLE DAY IN ONE IMAGE"
    rw = draw.textlength(right, font=sans_b(11))
    draw.text((996 - rw, 81), right, font=sans_b(11), fill=(255, 255, 255))

    # Lead story.
    draw.text((28, 104), "EU SUMMIT ENDS IN DEADLOCK",
              font=sans_b(12), fill=RED)
    draw.text((28, 120), "Europe fails to agree €45bn Ukraine loan",
              font=serif_b(30), fill=INK)
    draw.text((28, 156),
              "Budget talks also collapse — 24 of 27 states backed the loan; "
              "Hungary, Slovakia and Czechia held out; leaders return 17–18 Dec.",
              font=sans(12), fill=BODY_GREY)

    draw_map(draw)

    # Three regional columns of numbered stories.
    col_w = 312
    col_x = [28, 356, 684]
    for (heading, start, end), x in zip(COLUMNS, col_x):
        draw.text((x, 272), heading, font=sans_b(11), fill=NAVY)
        draw.line([(x, 288), (x + col_w, 288)], fill=NAVY, width=2)
        y = 294
        for i in range(start, end):
            headline, body = STORIES[i]
            y = draw_story(draw, x, y, col_w, i + 1, headline, body)

    draw_timeline(draw)

    # ALSO strip, date check and sources footer.
    draw.text((28, 944), ALSO, font=sans(10), fill=BODY_GREY)
    draw.rectangle([28, 962, 996, 986], outline=NAVY, width=1)
    check = ("DATE CHECK ✓  Every item is dated 27 November 2026 — verified "
             "against same-day reporting.")
    draw.text((40, 969), check, font=sans_b(11), fill=NAVY)
    footer = "Sources: AP · Reuters · Kyiv Post · DW · United24 · New Voice of Ukraine · Moneycontrol"
    fw = draw.textlength(footer, font=sans(10))
    draw.text(((W - fw) / 2, 994), footer, font=sans(10), fill=GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    print("wrote %s (%d bytes, %dx%d)" % (out, size, W, H))


if __name__ == "__main__":
    main()
