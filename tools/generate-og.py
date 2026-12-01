#!/usr/bin/env python3
"""Build static 1200×630 Open Graph images for DownloadPlanner.

Run from the repository root:

    python3 tools/generate-og.py

Requires Pillow (pip install pillow). Images are written to img/og/ and
committed. Pages reference those files; nothing is rendered at request time.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "img" / "og"
W, H = 1200, 630

NAVY = (23, 50, 77)
CORAL = (255, 122, 89)
PURPLE = (91, 63, 140)
LAVENDER = (236, 228, 247)
WHITE = (255, 255, 255)
MUTED = (201, 217, 234)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# (filename, heading, supporting line). Copy is the page name only — no ratings or counts.
PAGES = [
    ("home.png", "Free trip and budget calculators", "Trip budget, group split, ski cost, and vacation savings."),
    ("calculators.png", "Free Travel Budget Calculators, No Sign-Up", "Plan a trip budget, split group costs, price a ski trip, and save each month."),
    ("trip-budget-calculator.png", "Trip Budget Calculator", "Lodging, transport, food, activities, and a buffer."),
    ("group-trip-cost-splitter.png", "Group Trip Cost Splitter", "Who paid, who shares, and who owes whom."),
    ("ski-trip-cost-calculator.png", "Ski Trip Cost Calculator", "Passes, rentals, and lodging. Ski days stay separate from nights."),
    ("vacation-savings-calculator.png", "Vacation Savings Calculator", "A target and a date, as a monthly and weekly amount."),
    ("privacy.png", "Privacy Policy", "Calculator inputs stay in the browser."),
    ("about.png", "About DownloadPlanner", "Free calculators and spreadsheet planners."),
    ("404.png", "Page not found", "DownloadPlanner"),
    ("blog.png", "Trip planning guides", "Budget a trip, save toward it, and share the cost."),
    ("how-to-budget-for-a-trip.png", "How to Budget for a Trip", "Costs, a buffer, and a per-person figure."),
    ("how-to-save-money-on-a-trip.png", "10 Ways to Save Money on a Trip", "Set a total, cap the big lines, and save toward a date."),
    ("how-much-does-a-ski-trip-cost.png", "How much does a ski trip cost?", "Official lift and rental rates, plus lodging, food and travel."),
    ("how-much-to-save-for-a-vacation.png", "How much should you save for a vacation?", "Subtract what you have, divide by the time left, and check the date."),
    ("road-trip-budget.png", "How to budget for a road trip", "Gas from miles and a fuel price, then lodging, food, tolls and a buffer."),
    ("splitwise-alternative.png", "Free Splitwise Alternative", "A one-off group trip, in the browser, with no account."),
]


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, face, max_width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=face) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def render(name, heading, support):
    img = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, W, 18), fill=CORAL)
    draw.rectangle((0, H - 18, W, H), fill=PURPLE)
    # Simple ridgeline, same navy/lavender palette as the site footer.
    draw.polygon([(0, 470), (180, 360), (340, 430), (520, 300), (700, 420), (880, 330), (1040, 430), (1200, 360), (1200, 470)], fill=(32, 66, 99))
    draw.polygon([(0, 500), (160, 410), (360, 480), (560, 390), (760, 470), (980, 400), (1200, 460), (1200, 612), (0, 612)], fill=(18, 40, 62))

    brand = font(FONT_BOLD, 42)
    head = font(FONT_BOLD, 64)
    sub = font(FONT_REG, 32)
    mark = Image.open(ROOT / "img/logo.png").convert("RGBA").resize((88, 88), Image.Resampling.LANCZOS)
    img.paste(mark, (72, 40), mark)
    draw.text((176, 62), "DownloadPlanner", font=brand, fill=CORAL)
    y = 150
    for line in wrap(draw, heading, head, 1040):
        draw.text((72, y), line, font=head, fill=WHITE)
        y += 76
    y += 8
    for line in wrap(draw, support, sub, 1040):
        draw.text((72, y), line, font=sub, fill=LAVENDER if name != "404.png" else MUTED)
        y += 44

    path = OUT / name
    img.save(path, "PNG", optimize=True)
    return path


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, heading, support in PAGES:
        path = render(name, heading, support)
        with path.open("rb") as fh:
            fh.seek(16)
            w = int.from_bytes(fh.read(4), "big")
            h = int.from_bytes(fh.read(4), "big")
        if (w, h) != (W, H):
            raise SystemExit(f"{path} is {w}x{h}, expected {W}x{H}")
        print(f"wrote {path.relative_to(ROOT)} {w}x{h}")


if __name__ == "__main__":
    main()
