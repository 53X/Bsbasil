"""Craftvanta client guides — design-token neo system + Shopify screenshots."""

import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent
FONT_DIR = ROOT / "fonts"
SHOTS = ROOT / "shots"
TOKENS = json.loads((ROOT / "design-tokens.json").read_text(encoding="utf-8"))
P = TOKENS["primitive"]
S = TOKENS["semantic"]
C = TOKENS["component"]

LOGO = ROOT / S["logo"]["file"]

pdfmetrics.registerFont(TTFont("Display", str(FONT_DIR / "Outfit-Black-Static.ttf")))
pdfmetrics.registerFont(TTFont("Sans", str(FONT_DIR / "DMSans-Medium.ttf")))
pdfmetrics.registerFont(TTFont("SansBold", str(FONT_DIR / "DMSans-Bold.ttf")))

W, H = A4
# Semantic → primitive (no raw hex scattered in draw code)
PAPER = P["color"]["paper"]
INK = P["color"]["ink"]
MUTED = P["color"]["muted"]
YELLOW = P["color"]["yellow"]
WHITE = P["color"]["white"]
ACCENTS = [
    P["color"]["yellow"],
    P["color"]["pink"],
    P["color"]["blue"],
    P["color"]["green"],
    P["color"]["orange"],
    P["color"]["violet"],
    P["color"]["cyan"],
]
ML = MR = int(P["space"]["13"])
FOOT = int(S["space"]["footer"])
CONTENT_W = W - ML - MR
BORDER_W = float(P["border"]["width"])
SHADOW = int(P["border"]["shadow"])
LOGO_COVER = int(S["logo"]["coverSize"])
LOGO_HEADER = int(S["logo"]["headerSize"])
LOGO_CLEAR = int(S["logo"]["clearSpace"])

# Real Shopify admin captures (from earlier guide versions + Chrome captures)
SHOT = {
    "products": "Update-a-product_p2_0.png",
    "product-edit": "Update-a-product_p3_0.png",
    "price-stock": "Update-a-product_p4_0.png",
    "category-metafields": "Update-a-product_p5_1.png",
    "metaobjects": "metaobjects-colourway.png",
    "metaobjects-alt": "Update-a-product_p5_0.png",
    "colourway-add": "Update-a-product_p6_0.png",
    "product-colourways": "product-colourways.png",
    "labels": "Update-a-product_p6_1.png",
    "content-metaobjects": "Update-website-content_p2_0.png",
    "about": "Update-website-content_p3_0.png",
    "about-fields": "Update-website-content_p3_1.png",
    "contact": "Update-website-content_p4_0.png",
    "bestsellers": "Update-website-content_p5_0.png",
    "homepage-promo": "Update-website-content_p6_0.png",
    "shop-lines": "Update-website-content_p7_0.png",
    "shop-settings": "Update-website-content_p8_0.png",
    "discount-create": "Run-a-discount_p2_0.png",
    "discount-home": "Run-a-discount_p3_0.png",
    "discount-home-b": "Run-a-discount_p3_1.png",
    "discount-see": "Run-a-discount_p4_0.png",
}


def rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) / 255 for i in (0, 2, 4))


def wrap(text, font, size, width):
    lines = []
    for paragraph in text.split("\n"):
        current = ""
        for word in paragraph.split():
            trial = word if not current else f"{current} {word}"
            if pdfmetrics.stringWidth(trial, font, size) <= width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        lines.append(current)
    return lines or [""]


class Guide:
    def __init__(self, path, code, section):
        self.path = path
        self.code = code
        self.section = section
        self.canvas = canvas.Canvas(str(path), pagesize=A4)
        self.canvas.setTitle(path.stem.replace("-", " "))
        self.canvas.setAuthor("Craftvanta")
        self.page = 0
        self.y = 0

    def _fill(self, dots=False):
        self.canvas.setFillColorRGB(*rgb(PAPER))
        self.canvas.rect(0, 0, W, H, fill=1, stroke=0)
        if dots:
            self.canvas.setFillColorRGB(*rgb(INK))
            for x in range(int(ML / 2), int(W - MR / 2), 18):
                for y in range(int(FOOT), int(H - 40), 18):
                    self.canvas.circle(x, y, 0.7, fill=1, stroke=0)

    def _palette(self, y=16):
        piece = CONTENT_W / len(ACCENTS)
        for i, color in enumerate(ACCENTS):
            self.canvas.setFillColorRGB(*rgb(color))
            self.canvas.rect(ML + i * piece, y, piece + 0.4, 5, fill=1, stroke=0)

    def _neo(self, x, y, w, h, fill=WHITE, shadow=None):
        # Component: neo card — 3px ink border + hard offset shadow (brand lock)
        shadow = SHADOW if shadow is None else shadow
        self.canvas.setFillColorRGB(*rgb(INK))
        self.canvas.rect(x + shadow, y - shadow, w, h, fill=1, stroke=0)
        self.canvas.setFillColorRGB(*rgb(fill))
        self.canvas.setStrokeColorRGB(*rgb(INK))
        self.canvas.setLineWidth(BORDER_W)
        self.canvas.rect(x, y, w, h, fill=1, stroke=1)

    def _text(self, value, x, y, font, size, color):
        self.canvas.setFont(font, size)
        self.canvas.setFillColorRGB(*rgb(color))
        self.canvas.drawString(x, y, value)

    def _marker(self, text, x, y, size=28):
        width = pdfmetrics.stringWidth(text, "Display", size)
        self.canvas.setFillColorRGB(*rgb(YELLOW))
        self.canvas.rect(x - 4, y - 4, width + 10, size * 0.34, fill=1, stroke=0)
        self._text(text, x, y, "Display", size, INK)

    def cover(self, kicker, title, deck, close):
        self._fill(dots=True)
        if LOGO.exists():
            # Full Instagram mark — whole circle, clear space, no crop
            tile = LOGO_COVER + LOGO_CLEAR
            self._neo(ML, H - 118 - LOGO_CLEAR, tile, tile, fill=PAPER)
            self.canvas.drawImage(
                ImageReader(str(LOGO)),
                ML + LOGO_CLEAR / 2,
                H - 118 - LOGO_CLEAR / 2,
                LOGO_COVER,
                LOGO_COVER,
                mask="auto",
                preserveAspectRatio=True,
            )
            tx = ML + tile + LOGO_CLEAR
            self._text("CRAFTVANTA", tx, H - 78, "Display", 16, INK)
            self._text("AI Creative Studio  ·  @craft.vanta", tx, H - 98, "Sans", 10, MUTED)
        self._neo(W - MR - 78, H - 250, 78, 54, fill=YELLOW)
        self.canvas.setFont("Display", 28)
        self.canvas.setFillColorRGB(*rgb(INK))
        self.canvas.drawCentredString(W - MR - 39, H - 222, self.code)
        self._text(kicker.upper(), ML, H - 300, "Sans", 11, MUTED)
        y = H - 360
        title_size = int(C["cover"]["titleSize"])
        for line, marked in title:
            if marked:
                self._marker(line, ML, y, title_size)
            else:
                self._text(line, ML, y, "Display", title_size, INK)
            y -= 58
        y -= 16
        for line in wrap(deck, "Sans", int(C["cover"]["deckSize"]), 320):
            self._text(line, ML, y, "Sans", int(C["cover"]["deckSize"]), MUTED)
            y -= 18
        chip_y = 128
        for i, line in enumerate(close):
            self.canvas.setFillColorRGB(*rgb(ACCENTS[i % len(ACCENTS)]))
            self.canvas.setStrokeColorRGB(*rgb(INK))
            self.canvas.setLineWidth(BORDER_W)
            self.canvas.rect(ML, chip_y - 2, 14, 14, fill=1, stroke=1)
            self._text(line, ML + 26, chip_y, "Sans", 12, INK)
            chip_y -= int(C["cover"]["chipGap"])
        self._palette(36)
        self.canvas.showPage()
        self.page += 1

    def chrome(self):
        self._fill()
        brand_size = int(C["chrome"]["brandSize"])
        meta_size = int(C["chrome"]["metaSize"])
        if LOGO.exists():
            self.canvas.drawImage(
                ImageReader(str(LOGO)),
                ML,
                H - 40 - LOGO_HEADER / 4,
                LOGO_HEADER,
                LOGO_HEADER,
                mask="auto",
                preserveAspectRatio=True,
            )
            self._text("CRAFTVANTA", ML + LOGO_HEADER + LOGO_CLEAR, H - 36, "Display", brand_size, INK)
        else:
            self._text("CRAFTVANTA", ML, H - 36, "Display", brand_size, INK)
        self.canvas.setFont("Sans", meta_size)
        self.canvas.setFillColorRGB(*rgb(MUTED))
        self.canvas.drawRightString(W - MR, H - 36, f"{self.code}  ·  {self.section}")
        self.canvas.setStrokeColorRGB(*rgb(INK))
        self.canvas.setLineWidth(BORDER_W)
        self.canvas.line(ML, H - 50, W - MR, H - 50)
        self.canvas.line(ML, FOOT - 8, W - MR, FOOT - 8)
        self._palette(16)
        self._text("craftvanta.in", ML, 36, "Sans", 8, MUTED)
        self.canvas.setFont("Display", 12)
        self.canvas.setFillColorRGB(*rgb(INK))
        self.canvas.drawRightString(W - MR, 34, f"{self.page + 1:02d}")

    def open(self, kicker, title):
        self.chrome()
        self._text(kicker.upper(), ML, H - 88, "Sans", 10, MUTED)
        self._marker(title, ML, H - 126, 28)
        self.y = H - 172

    def need(self, height):
        if self.y - height < FOOT + 18:
            self.close_page()
            self.chrome()
            self.y = H - 78

    def lede(self, text):
        for line in wrap(text, "Sans", 11.5, CONTENT_W):
            self.need(18)
            self._text(line, ML, self.y, "Sans", 11.5, MUTED)
            self.y -= 16
        self.y -= 16

    def steps(self, items):
        for index, (title, note) in enumerate(items, start=1):
            note_lines = wrap(note, "Sans", 10.5, CONTENT_W - 42) if note else []
            self.need(36 + len(note_lines) * 14)
            self.canvas.setFillColorRGB(*rgb(ACCENTS[(index - 1) % len(ACCENTS)]))
            self.canvas.setStrokeColorRGB(*rgb(INK))
            self.canvas.setLineWidth(BORDER_W)
            bw = int(C["stepBadge"]["width"])
            bh = int(C["stepBadge"]["height"])
            self.canvas.rect(ML, self.y - 4, bw, bh, fill=1, stroke=1)
            self.canvas.setFont("Display", 10)
            self.canvas.setFillColorRGB(*rgb(INK))
            self.canvas.drawCentredString(ML + 14, self.y + 2, f"{index:02d}")
            self._text(title, ML + 42, self.y, "Display", 13, INK)
            self.y -= 17
            for line in note_lines:
                self._text(line, ML + 42, self.y, "Sans", 10.5, MUTED)
                self.y -= 14
            self.y -= 16

    def rows(self, items):
        left_w, right_x = 150, ML + 170
        right_w = W - MR - right_x
        for index, (field, detail) in enumerate(items):
            left = wrap(field, "Display", 11, left_w)
            right = wrap(detail, "Sans", 10.5, right_w)
            self.need(max(len(left), len(right)) * 14 + 18)
            ly = ry = self.y
            self.canvas.setFont("Display", 11)
            self.canvas.setFillColorRGB(*rgb(INK))
            for line in left:
                self.canvas.drawString(ML, ly, line)
                ly -= 14
            self.canvas.setFont("Sans", 10.5)
            self.canvas.setFillColorRGB(*rgb(MUTED))
            for line in right:
                self.canvas.drawString(right_x, ry, line)
                ry -= 14
            self.y -= max(len(left), len(right)) * 14 + 6
            self.canvas.setStrokeColorRGB(*rgb(INK))
            self.canvas.setLineWidth(1.2)
            self.canvas.line(ML, self.y + 2, W - MR, self.y + 2)
            self.canvas.setFillColorRGB(*rgb(ACCENTS[index % len(ACCENTS)]))
            self.canvas.rect(ML, self.y + 1, 16, 3, fill=1, stroke=0)
            self.y -= 16

    def note(self, text):
        lines = wrap(text, "Sans", 10.5, CONTENT_W - 28)
        box_h = 16 + len(lines) * 14
        self.need(box_h + 14)
        self.y -= 4
        self._neo(ML, self.y - box_h + 12, CONTENT_W, box_h, fill=YELLOW, shadow=4)
        ty = self.y - 4
        for line in lines:
            self._text(line, ML + 14, ty, "Sans", 10.5, INK)
            ty -= 14
        self.y -= box_h + 18

    def shot(self, key, caption=None, max_h=210):
        name = SHOT.get(key, key)
        path = SHOTS / name
        if not path.exists():
            return
        img = ImageReader(str(path))
        iw, ih = img.getSize()
        scale = min(CONTENT_W / iw, max_h / ih)
        dw, dh = iw * scale, ih * scale
        self.need(dh + 28)
        if caption:
            self._text(caption, ML, self.y, "Sans", 9, MUTED)
            self.y -= 18
        x = ML + (CONTENT_W - dw) / 2
        self.canvas.setFillColorRGB(*rgb(INK))
        self.canvas.rect(x + 4, self.y - dh - 4, dw, dh, fill=1, stroke=0)
        self.canvas.drawImage(img, x, self.y - dh, width=dw, height=dh, preserveAspectRatio=True, mask="auto")
        self.canvas.setStrokeColorRGB(*rgb(INK))
        self.canvas.setLineWidth(BORDER_W)
        self.canvas.rect(x, self.y - dh, dw, dh, fill=0, stroke=1)
        self.y -= dh + 20

    def close_page(self):
        self.canvas.showPage()
        self.page += 1

    def save(self):
        self.canvas.save()


def _box(g, x, y, w, h, title, sub, key=False, sub2=None):
    g._neo(x, y, w, h, fill=YELLOW if key else WHITE, shadow=4)
    if sub2:
        mid = y + h / 2
        g._text(title, x + 12, mid + 14, "Display", 12, INK)
        g._text(sub, x + 12, mid - 2, "Sans", 9, MUTED)
        g._text(sub2, x + 12, mid - 16, "Sans", 8, MUTED)
    else:
        # Vertically balanced for tall flow cards
        g._text(title, x + 12, y + h / 2 + 6, "Display", 13, INK)
        g._text(sub, x + 12, y + h / 2 - 12, "Sans", 10, MUTED)


def _arrow_down(g, x, y_top, y_bot):
    c = g.canvas
    c.setStrokeColorRGB(*rgb(INK))
    c.setFillColorRGB(*rgb(INK))
    c.setLineWidth(2.2)
    tip = y_bot + 6
    c.line(x, y_top - 2, x, tip + 10)
    path = c.beginPath()
    path.moveTo(x, tip)
    path.lineTo(x - 6, tip + 10)
    path.lineTo(x + 6, tip + 10)
    path.close()
    c.drawPath(path, fill=1, stroke=0)


def _flow_chain(g, cards, fh=None, gap_v=None):
    """Vertical neo cards with down arrows. Fits the current page — no page break."""
    n = len(cards)
    floor = FOOT + 28
    available = max(g.y - floor, 280)
    gap_v = gap_v if gap_v is not None else 32
    fh = fh if fh is not None else max(56, int((available - (n - 1) * gap_v) / n))
    # Cap so title + chain stay on this page
    while n * fh + (n - 1) * gap_v > available and fh > 52:
        fh -= 2
    while n * fh + (n - 1) * gap_v > available and gap_v > 22:
        gap_v -= 2
    # Spend leftover into gaps so the band feels full
    used = n * fh + (n - 1) * gap_v
    if used < available - 16 and n > 1:
        gap_v += (available - 16 - used) // (n - 1)
    fw = CONTENT_W
    y = g.y - fh
    xs = ML + fw / 2
    bottoms = []
    tops = []
    for title, sub, key in cards:
        tops.append(y + fh)
        bottoms.append(y)
        _box(g, ML, y, fw, fh, title, sub, key=key)
        y -= gap_v + fh
    for i in range(n - 1):
        _arrow_down(g, xs, bottoms[i], tops[i + 1])
    g.y = bottoms[-1] - 8


def product_guide():
    g = Guide(ROOT / "Craftvanta-Bsbasil-Update-a-product.pdf", "01", "Products")
    g.cover(
        "Products",
        [("Update", False), ("a product", True)],
        "Shopify admin. Save. Wait one minute. Refresh the site.",
        ["Open Products.", "Edit. Save.", "Custom colours covered."],
    )

    g.open("Open", "The product")
    g.lede("Sign in to the Bsbasil Shopify admin.")
    g.steps(
        [
            ("Products", "Left menu."),
            ("Open a name", "Or Add product."),
            ("Status = Active", "Draft stays off the site."),
            ("Save", "Top right. After every change."),
        ]
    )
    g.shot("products", "Shopify admin → Products", max_h=220)
    g.close_page()

    g.open("Edit", "Name and photos")
    g.shot("product-edit", "Title, description, media, Active", max_h=220)
    g.rows(
        [
            ("Description", "First sentence stands alone. New lines = points."),
            ("Media", "First photo = catalog card."),
            ("Alt text", "Short line on each photo."),
        ]
    )
    g.close_page()

    g.open("Price", "Price and stock")
    g.steps(
        [
            ("Price", "What they pay. Per variant."),
            ("Compare-at", "Sale only. Must be higher than Price."),
            ("Inventory", "Quantity you can sell."),
            ("Save", "Live in about a minute."),
        ]
    )
    g.shot("price-stock", "Price, Compare-at, Inventory", max_h=220)
    g.note("Clear Compare-at when the sale ends. Sold out shows Notify me.")
    g.close_page()

    g.open("Fit", "Sizes and colours")
    g.lede("Variants = what they buy. Category Size and Color = filters and chips.")
    g.rows(
        [
            ("Variants", "Options named Size and Color."),
            ("Category · Size", "Fills Shop by age."),
            ("Category · Color", "Solid colour chips."),
        ]
    )
    g.shot("category-metafields", "Category metafields — Size and Color", max_h=220)
    g.close_page()

    g.open("Colour", "Add a custom colour")
    g.lede("Colourway for a split dye, or a name Shopify Color does not have.")
    g.steps(
        [
            ("Content → Metaobjects", "Left menu."),
            ("Open Colourway", "In the type list."),
            ("Add entry", "New colourway."),
        ]
    )
    g.shot("metaobjects", "Metaobjects — Colourway", max_h=220)
    g.close_page()

    g.open("Colour", "Fill Name and dyes")
    g.steps(
        [
            ("Name", "Chip label. Example: Mint Pink."),
            ("Top colour", "Hex. Example: #7FDBE8."),
            ("Bottom colour", "Hex. Same as top for a solid."),
            ("Save", "Status Active."),
        ]
    )
    g.shot("colourway-add", "Name, Top colour, Bottom colour", max_h=220)
    g.note("Same name as a Shopify Color = that chip gets your dyes. New name = its own chip.")
    g.close_page()

    g.open("Colour", "Put it on a product")
    g.steps(
        [
            ("Open the product", "Products → open it."),
            ("Product metafields", "Scroll down."),
            ("Colourways", "Select the entry you made."),
            ("Save", "Wait one minute. Refresh the site."),
        ]
    )
    g.shot("product-colourways", "Product metafields → Colourways", max_h=220)
    g.note("Missing on the site? Colourway saved, selected here, product Active.")
    g.close_page()

    g.open("Place", "Labels")
    g.lede(
        "Labels tell the site how to group and mark a product. "
        "They are not colours or sizes — those are variants and Colourways. "
        "Set them on the right under Product organization."
    )
    g.shot("product-edit", max_h=190)
    g.rows(
        [
            (
                "Type",
                "What kind of product it is. Drives the catalog category filter "
                "(Romper, Sleepwear, Sets, Winter wear, Accessories).",
            ),
            (
                "Tags → badge",
                "A short mark on the product card and page. Use exactly one of: "
                "Bestseller, New, or Gift Pick. If more than one, Bestseller shows.",
            ),
            (
                "Collections",
                "Groups products for homepage rails (e.g. Bestsellers). "
                "Drag order inside that collection = order on the homepage.",
            ),
        ]
    )
    g.note(
        "Optional card offer: Product metafields → Discount code. "
        "Same spelling as Discounts. Not a label — it only attaches a code to this product."
    )
    g.close_page()
    g.save()


def content_guide():
    g = Guide(ROOT / "Craftvanta-Bsbasil-Update-website-content.pdf", "02", "Website")
    g.cover(
        "Website",
        [("Update", False), ("the words", True)],
        "Edit Metaobjects in Shopify. Do not add a second About or Contact.",
        ["Content → Metaobjects.", "Open the entry.", "Edit. Save."],
    )

    g.open("Find", "Where words live")
    g.steps(
        [
            ("Content → Metaobjects", "Same login as products."),
            ("Open the type", "About page, Contact page, and so on."),
            ("Open the entry", "Change fields. Save."),
        ]
    )
    g.shot("content-metaobjects", "Shopify → Content → Metaobjects", max_h=220)
    g.note("A second About or Contact is ignored. Keep the original entry.")
    g.close_page()

    g.open("About", "The story")
    g.shot("about", "About page — keep handle about, Status Active", max_h=220)
    g.shot("about-fields", "Fields: eyebrow, heading, story, values…", max_h=200)
    g.close_page()

    g.open("Contact", "The page")
    g.lede("Form opens WhatsApp.")
    g.shot("contact", "Contact page — phone, email, form copy", max_h=220)
    g.rows(
        [
            ("Phone link", "No spaces. Example: tel:+917700905962."),
        ]
    )
    g.close_page()

    g.open("Home", "Bestsellers")
    g.shot("bestsellers", "Bestseller section — handle bestsellers", max_h=220)
    g.note("Drag products in the collection to change homepage order.")
    g.close_page()

    g.open("Home", "Offers")
    g.lede("One Homepage promotion entry = one offer block.")
    g.shot("homepage-promo", "Heading, message, code, product", max_h=220)
    g.note("Delete the entry to remove that offer.")
    g.close_page()

    g.open("Shop", "Lines on every product")
    g.lede("Settings → Metafields → Shop. Change the value. Leave the name.")
    g.shot("shop-lines", "Delivery, returns, GST, COD", max_h=210)
    g.shot("shop-settings", "Where those shop lines are set", max_h=200)
    g.close_page()

    g.open("Fixed", "Ask Craftvanta")
    g.lede("These live in code. Email hello@craftvanta.com.")
    g.rows(
        [
            ("Homepage hero", "Headline and buttons."),
            ("Shop by age labels", "Age names on the homepage."),
            ("Trust / FIRSTPURCHASE lines", "Moving banners."),
            ("FAQ, privacy, terms, menus", "Those pages and links."),
        ]
    )
    g.close_page()
    g.save()


def discount_guide():
    g = Guide(ROOT / "Craftvanta-Bsbasil-Run-a-discount.pdf", "03", "Discounts")
    g.cover(
        "Discounts",
        [("Run", False), ("a discount", True)],
        "Sale price or code — Shopify admin only.",
        ["Set it in admin.", "Optional homepage offer.", "Turn it off when done."],
    )

    g.open("Sale", "No code")
    g.steps(
        [
            ("Open the product", "Each variant has its own price."),
            ("Set Price", "What they pay."),
            ("Set Compare-at", "Old price. Must be higher."),
            ("Save", "Site shows crossed-out price and % off."),
            ("End sale", "Clear Compare-at. Save."),
        ]
    )
    g.shot("price-stock", "Price and Compare-at", max_h=220)
    g.note("You do not type the percentage. Shopify calculates it.")
    g.close_page()

    g.open("Code", "Create it")
    g.steps(
        [
            ("Discounts → Create", "Left menu."),
            ("Pick a type", "Amount off products, order, Buy X get Y, or free shipping."),
            ("Code", "Capitals, no spaces. Example: WELCOME10."),
            ("Value + products", "Percent or amount. Choose products."),
            ("Limits + Active", "Dates, uses. Save."),
        ]
    )
    g.shot("discount-create", "Shopify → Discounts", max_h=220)
    g.note("Automatic discounts are checkout-only. Homepage offers need a code.")
    g.close_page()

    g.open("Home", "Show on the site")
    g.steps(
        [
            ("Content → Metaobjects", "Homepage promotion → Add entry."),
            ("Heading + message", "Button can stay blank."),
            ("Discount code", "Same spelling as the code."),
            ("Save", "Appears under Offers."),
        ]
    )
    g.shot("discount-home", "Homepage promotion fields", max_h=210)
    g.shot("discount-home-b", "Offer entry with discount code", max_h=200)
    g.close_page()

    g.open("Stop", "End it")
    g.steps(
        [
            ("Turn code off", "Inactive, or end date today."),
            ("Remove homepage block", "Delete the promotion or clear its code."),
            ("End sale price", "Clear Compare-at."),
        ]
    )
    g.shot("discount-see", "Blank offer line? Check spelling and dates", max_h=210)
    g.close_page()
    g.save()


def structure_guide():
    g = Guide(ROOT / "Craftvanta-Bsbasil-How-the-shop-runs.pdf", "04", "Structure")
    g.cover(
        "Structure",
        [("How the", False), ("shop runs", True)],
        "What you change in Shopify. What Craftvanta keeps.",
        ["Your accounts.", "Your day-to-day edits.", "What we keep."],
    )

    # Ownership map — diagram only (no duplicate rows page)
    g.open("Picture", "One map")
    gap_x = 24
    floor = FOOT + 28
    legend_h, craft_h, pad = 44, 64, 20
    # Fill the band: legend + pad + row1 + row_gap + row2 + pad + craft
    available = g.y - 4 - floor - legend_h - craft_h - pad * 2
    row_gap = 40
    bh = max(72, int((available - row_gap) / 2))
    bw = (CONTENT_W - 2 * gap_x) / 3
    x1, x2, x3 = ML, ML + bw + gap_x, ML + 2 * (bw + gap_x)
    top = g.y - 4
    g._neo(ML, top - legend_h, CONTENT_W, legend_h, fill=YELLOW, shadow=4)
    g._text("Bsbasil owns the accounts", ML + 14, top - 16, "Display", 13, INK)
    g._text("Craftvanta builds code into your fork", ML + 14, top - 34, "Sans", 9, MUTED)
    y1 = top - legend_h - pad - bh
    y2 = y1 - row_gap - bh
    _box(g, x1, y1, bw, bh, "Domain", "bsbasil.com", True, "DNS")
    _box(g, x2, y1, bw, bh, "Vercel", "Live host", True, "Deploy target")
    _box(g, x3, y1, bw, bh, "Shopify", "Catalog + checkout", True, "Day-to-day edits")
    _box(g, x1, y2, bw, bh, "GitHub", "packology/Bsbasil", True, "Your fork")
    _box(g, x2, y2, bw, bh, "Supabase", "Sign-in + waitlist", True, "Auth data")
    _box(g, x3, y2, bw, bh, "Resend", "Restock mail", True, "Outbound email")
    y3 = y2 - pad - craft_h
    _box(
        g,
        ML,
        y3,
        CONTENT_W,
        craft_h,
        "Craftvanta",
        "Builds code → syncs to your fork → you keep accounts",
        False,
    )
    g.y = y3 - 12
    g.close_page()

    # Deploy flow — diagram only (no numbered steps / no URL note)
    g.open("Flow", "How code goes live")
    _flow_chain(
        g,
        [
            ("Craftvanta GitHub", "Studio updates the site code", False),
            ("Your fork", "github.com/packology/Bsbasil syncs updates", True),
            ("Vercel", "Deploys from your fork only", True),
            ("Live site", "https://bsbasil.vercel.app", True),
        ],
    )
    g.close_page()

    g.open("You", "What you change")
    g.lede("Day to day: Shopify admin.")
    g.rows(
        [
            ("Product / price / stock", "Products."),
            ("Custom colours", "See guide 01 — Colourway, then product Colourways."),
            ("About / Contact / offers", "Content → Metaobjects."),
            ("Discounts", "Discounts."),
        ]
    )
    g.shot("products", "Shopify → Products", max_h=220)
    g.close_page()

    g.open("Us", "What Craftvanta keeps")
    g.rows(
        [
            ("Page look / hero / menus", "Design and copy in site code."),
            ("Code changes", "Built on our GitHub, then synced to your fork."),
            ("Nightly stock check", "Cron job in the code."),
        ]
    )
    g.note("Email hello@craftvanta.com for hero, menus, or code changes.")
    g.close_page()

    # Notify me — diagram only (no duplicate steps + note)
    g.open("Alerts", "Sold out → Notify me")
    _flow_chain(
        g,
        [
            ("Notify me", "Customer signed in", True),
            ("Supabase", "Waitlist row saved", True),
            ("You", "Raise stock in Shopify", True),
            ("Nightly mail", "Resend when back", True),
        ],
    )
    g.close_page()
    g.save()


if __name__ == "__main__":
    missing = [v for v in SHOT.values() if not (SHOTS / v).exists()]
    if missing:
        print("MISSING", missing)
    product_guide()
    content_guide()
    discount_guide()
    structure_guide()
    print("guides built")
