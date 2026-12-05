"""Craftvanta client guides. Neo paper, ink, yellow — same system as craftvanta.in."""

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent
FONT_DIR = ROOT / "fonts"
LOGO = ROOT / "craftvanta-logo.png"

pdfmetrics.registerFont(TTFont("Display", str(FONT_DIR / "Outfit-Black-Static.ttf")))
pdfmetrics.registerFont(TTFont("Sans", str(FONT_DIR / "DMSans-Medium.ttf")))
pdfmetrics.registerFont(TTFont("SansBold", str(FONT_DIR / "DMSans-Bold.ttf")))

W, H = A4
ML = 56
MR = 56
PAPER = "#F4F0EA"
INK = "#111111"
MUTED = "#3F3F3F"
YELLOW = "#FFE135"
PINK = "#FF3D82"
BLUE = "#2563EB"
GREEN = "#22C55E"
ORANGE = "#FF6B2B"
VIOLET = "#7C3AED"
CYAN = "#06B6D4"
WHITE = "#FFFFFF"
FOOT = 64
ACCENTS = [YELLOW, PINK, BLUE, GREEN, ORANGE, VIOLET, CYAN]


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
            step = 18
            for x in range(int(ML / 2), int(W - MR / 2), step):
                for y in range(int(FOOT), int(H - 40), step):
                    self.canvas.circle(x, y, 0.7, fill=1, stroke=0)

    def _palette(self, y=28):
        strip = W - ML - MR
        piece = strip / len(ACCENTS)
        for index, color in enumerate(ACCENTS):
            self.canvas.setFillColorRGB(*rgb(color))
            self.canvas.rect(ML + index * piece, y, piece + 0.4, 5, fill=1, stroke=0)

    def _neo(self, x, y, w, h, fill=WHITE, shadow=6):
        self.canvas.setFillColorRGB(*rgb(INK))
        self.canvas.rect(x + shadow, y - shadow, w, h, fill=1, stroke=0)
        self.canvas.setFillColorRGB(*rgb(fill))
        self.canvas.setStrokeColorRGB(*rgb(INK))
        self.canvas.setLineWidth(2.4)
        self.canvas.rect(x, y, w, h, fill=1, stroke=1)

    def _color(self, value):
        self.canvas.setFillColorRGB(*rgb(value))

    def _text(self, value, x, y, font, size, color):
        self.canvas.setFont(font, size)
        self._color(color)
        self.canvas.drawString(x, y, value)

    def _marker(self, text, x, y, size=48):
        width = pdfmetrics.stringWidth(text, "Display", size)
        self.canvas.setFillColorRGB(*rgb(YELLOW))
        self.canvas.rect(x - 4, y - 4, width + 10, size * 0.34, fill=1, stroke=0)
        self._text(text, x, y, "Display", size, INK)

    def cover(self, kicker, title, deck, close):
        self._fill(dots=True)
        if LOGO.exists():
            self._neo(ML, H - 118, 54, 54, fill=WHITE, shadow=4)
            self.canvas.drawImage(
                ImageReader(str(LOGO)),
                ML + 5,
                H - 113,
                width=44,
                height=44,
                mask="auto",
            )
            self._text("CRAFTVANTA", ML + 72, H - 78, "Display", 16, INK)
            self._text("Creative studio  ·  Bengaluru", ML + 72, H - 98, "Sans", 10, MUTED)
        else:
            self._text("CRAFTVANTA", ML, H - 78, "Display", 16, INK)
            self._text("Creative studio  ·  Bengaluru", ML, H - 98, "Sans", 10, MUTED)

        badge_w, badge_h = 78, 54
        self._neo(W - MR - badge_w, H - 250, badge_w, badge_h, fill=YELLOW, shadow=5)
        self.canvas.setFont("Display", 28)
        self._color(INK)
        self.canvas.drawCentredString(W - MR - badge_w / 2, H - 222, self.code)

        self._text(kicker.upper(), ML, H - 300, "Sans", 11, MUTED)
        y = H - 360
        for line, marked in title:
            if marked:
                self._marker(line, ML, y, 46)
            else:
                self._text(line, ML, y, "Display", 46, INK)
            y -= 58

        y -= 10
        for line in wrap(deck, "Sans", 12, 300):
            self._text(line, ML, y, "Sans", 12, MUTED)
            y -= 18

        chip_y = 110
        for index, line in enumerate(close):
            color = ACCENTS[index % len(ACCENTS)]
            self.canvas.setFillColorRGB(*rgb(color))
            self.canvas.setStrokeColorRGB(*rgb(INK))
            self.canvas.setLineWidth(2)
            self.canvas.rect(ML, chip_y - 2, 14, 14, fill=1, stroke=1)
            self._text(line, ML + 26, chip_y, "Sans", 12, INK)
            chip_y -= 26

        self._palette(36)
        self.canvas.showPage()
        self.page += 1

    def open(self, kicker, title):
        self._fill()
        self._text("CRAFTVANTA", ML, H - 42, "Display", 11, INK)
        self.canvas.setFont("Sans", 9)
        self._color(MUTED)
        self.canvas.drawRightString(W - MR, H - 42, f"{self.code}  ·  {self.section}")
        self.canvas.setStrokeColorRGB(*rgb(INK))
        self.canvas.setLineWidth(2.2)
        self.canvas.line(ML, H - 56, W - MR, H - 56)
        self.canvas.line(ML, FOOT - 10, W - MR, FOOT - 10)
        self._palette(18)
        self._text("craftvanta.in", ML, 40, "Sans", 8, MUTED)
        self.canvas.setFont("Display", 12)
        self._color(INK)
        self.canvas.drawRightString(W - MR, 38, f"{self.page + 1:02d}")

        self._text(kicker.upper(), ML, H - 100, "Sans", 10, MUTED)
        self._marker(title, ML, H - 142, 30)
        self.y = H - 188

    def lede(self, text):
        for line in wrap(text, "Sans", 12, W - ML - MR):
            self._text(line, ML, self.y, "Sans", 12, MUTED)
            self.y -= 17
        self.y -= 18

    def steps(self, items):
        for index, (title, note) in enumerate(items, start=1):
            accent = ACCENTS[(index - 1) % len(ACCENTS)]
            self.canvas.setFillColorRGB(*rgb(accent))
            self.canvas.setStrokeColorRGB(*rgb(INK))
            self.canvas.setLineWidth(2)
            self.canvas.rect(ML, self.y - 4, 28, 22, fill=1, stroke=1)
            self.canvas.setFont("Display", 10)
            self._color(INK)
            self.canvas.drawCentredString(ML + 14, self.y + 2, f"{index:02d}")
            self._text(title, ML + 42, self.y, "Display", 13, INK)
            self.y -= 18
            if note:
                for line in wrap(note, "Sans", 10.5, W - MR - ML - 42):
                    self._text(line, ML + 42, self.y, "Sans", 10.5, MUTED)
                    self.y -= 15
            self.y -= 16
            if self.y < FOOT + 16:
                raise RuntimeError(f"Steps overflow on {self.path.name} page {self.page + 1}")

    def rows(self, items):
        left_width = 150
        right_x = ML + 176
        right_width = W - MR - right_x
        for index, (field, detail) in enumerate(items):
            left = wrap(field, "Display", 11, left_width)
            right = wrap(detail, "Sans", 10.5, right_width)
            height = max(len(left), len(right))
            left_y = self.y
            self.canvas.setFont("Display", 11)
            self._color(INK)
            for line in left:
                self.canvas.drawString(ML, left_y, line)
                left_y -= 14
            right_y = self.y
            self.canvas.setFont("Sans", 10.5)
            self._color(MUTED)
            for line in right:
                self.canvas.drawString(right_x, right_y, line)
                right_y -= 14
            self.y -= height * 14 + 10
            self.canvas.setStrokeColorRGB(*rgb(INK))
            self.canvas.setLineWidth(1.4)
            self.canvas.line(ML, self.y + 3, W - MR, self.y + 3)
            accent = ACCENTS[index % len(ACCENTS)]
            self.canvas.setFillColorRGB(*rgb(accent))
            self.canvas.rect(ML, self.y + 2, 18, 3, fill=1, stroke=0)
            self.y -= 16
            if self.y < FOOT + 16:
                raise RuntimeError(f"Rows overflow on {self.path.name} page {self.page + 1}")

    def note(self, text):
        self.y -= 10
        lines = wrap(text, "Sans", 11, W - ML - MR - 28)
        box_h = 18 + len(lines) * 15
        self._neo(ML, self.y - box_h + 14, W - ML - MR, box_h, fill=YELLOW, shadow=4)
        text_y = self.y - 4
        for line in lines:
            self._text(line, ML + 14, text_y, "Sans", 11, INK)
            text_y -= 15
        self.y -= box_h + 12

    def close_page(self):
        self.canvas.showPage()
        self.page += 1

    def save(self):
        self.canvas.save()


def product_guide():
    guide = Guide(ROOT / "Craftvanta-Bsbasil-Update-a-product.pdf", "01", "Products")
    guide.cover(
        "Products",
        [("Update", False), ("a product", True)],
        "Name, photos, price, sizes, colours, and labels.",
        ["Save.", "Wait one minute.", "Refresh the website."],
    )
    guide.open("Open", "The product")
    guide.steps(
        [
            ("Products", "Left menu in Shopify admin."),
            ("Open the name", "Add product, for a new one."),
            ("Status", "Active. A draft stays off the site."),
            ("Publishing", "The same channel as the other products."),
            ("Save", "Again after every change on the page."),
        ]
    )
    guide.close_page()

    guide.open("Words", "Name and photos")
    guide.rows(
        [
            ("Title", "The name on the catalog card and the product page."),
            ("Description", "Under the name. The first sentence stands alone. Each new line becomes a point."),
            ("Media", "The first photo is the card. The rest appear on the product page."),
            ("Alt text", "A short description on each photo."),
            ("Video", "A file in Media plays on the product page."),
        ]
    )
    guide.note("Use the same clear, simple photographs as the rest of the shop.")
    guide.close_page()

    guide.open("Price", "What they pay")
    guide.steps(
        [
            ("Price", "On every variant. The site shows the first variant that has one."),
            ("Compare-at", "Only for a sale, and only when it is higher than Price."),
            ("Inventory", "None left cannot be chosen. Sold out stays visible."),
            ("Save", "Prices refresh within about a minute."),
        ]
    )
    guide.note("Sold out shows Notify me. That waitlist lives in Supabase. When stock returns, email goes out.")
    guide.close_page()

    guide.open("Fit", "Sizes and colours")
    guide.rows(
        [
            ("Variants", "Name the options Size and Color. Each pair has its own price, photo, and quantity."),
            ("Category · Size", "This fills Shop by age. If it is set, age tags are ignored."),
            ("Age tags", "Only if Size is empty.\n0-3M, 3-6M, 6-12M, 12-18M, 18-24M, 24-30M, 30-36M."),
            ("Category · Color", "The colour chips."),
            ("Variant photo", "The photograph for that colour."),
        ]
    )
    guide.note("24-36M covers 24–30 and 30–36. In Size, 6–9 and 9–12 count as 6–12.")
    guide.close_page()

    guide.open("Colour", "A colour of your own")
    guide.lede("A single colour uses Category Color. A split dye, or a name Shopify does not have, uses Colourway.")
    guide.steps(
        [
            ("Content, then Metaobjects", "Open Colourway."),
            ("Add entry", "Name, Top colour, Bottom colour. Then save."),
            ("Open the product", "Product metafields, then Colourways."),
            ("Select the entry", "Save the product."),
        ]
    )
    guide.rows(
        [
            ("Same name as Color", "The chip keeps that name. The two colours fill it."),
            ("A new name", "Only the custom colourways show. The other colours hide."),
        ]
    )
    guide.note("Example. Top #7FDBE8. Bottom #F4A7C5.")
    guide.close_page()

    guide.open("Place", "Where it sits")
    guide.rows(
        [
            ("Type", "Romper, Sleepwear, Sets, Winter wear, or Accessories."),
            ("Bestseller", "A label. This one shows first."),
            ("New", "A label, unless Bestseller is also set."),
            ("Gift Pick", "A label, unless Bestseller or New is also set."),
            ("featured", "Sorts the catalog by Featured. It prints no label."),
            ("Collections", "The order in the collection is the order on the homepage."),
            ("Discount code", "Under Metafields. The same spelling as the code in Discounts."),
        ]
    )
    guide.note("If it is missing: Active, published, and one variant with a price. Then refresh from the catalog.")
    guide.close_page()
    guide.save()


def content_guide():
    guide = Guide(ROOT / "Craftvanta-Bsbasil-Update-website-content.pdf", "02", "Website")
    guide.cover(
        "Website",
        [("Update", False), ("the words", True)],
        "The lines the site reads from Shopify. Product names and prices are in the product guide.",
        ["Edit the entries that exist.", "Do not add a second one."],
    )
    guide.open("Find", "Where the words live")
    guide.steps(
        [
            ("Shopify admin", "The same login as products."),
            ("Content, then Metaobjects", "The list of content types."),
            ("If Content is hidden", "Settings, Custom data, Metaobjects."),
            ("Open the named entry", "Change the fields. Save."),
        ]
    )
    guide.note("A second About page or Contact page is ignored. The site keeps the original.")
    guide.close_page()

    guide.open("About", "The story")
    guide.lede("About page. Handle about. Stay Active. Heading is required, or the original page returns.")
    guide.rows(
        [
            ("Eyebrow, heading, accent", "The top of the page."),
            ("Lede", "The short paragraph under the title."),
            ("Story", "The longer paragraph."),
            ("Values", "Heading, accent, and intro. Each promise is its own entry: Title and Description. Select them in order."),
            ("Safety", "Heading, accent, and body. Badges go one per line."),
            ("Founder", "Eyebrow, quote, and name."),
            ("Closing", "Heading, accent, and body. The button label. Blank says Shop Now. The link. /catalog stays on the site."),
        ]
    )
    guide.close_page()

    guide.open("Contact", "The page")
    guide.lede("Contact page. Handle contact. The form still opens WhatsApp.")
    guide.rows(
        [
            ("Eyebrow, heading, accent", "The top. Heading is required."),
            ("Subheading", "The sentence under the title."),
            ("Details", "The heading and the sentence above the phone and email."),
            ("Email", "The address on the page."),
            ("Phone", "As it should be read. +91 77009 05962."),
            ("Phone link", "The same number, with no spaces. tel:+917700905962."),
            ("Location, hours, response", "The three short lines."),
            ("Trust", "The small note beside the details."),
            ("Form", "The heading and accent beside the form."),
            ("After sending", "The heading, the sentence, and the button."),
        ]
    )
    guide.close_page()

    guide.open("Home", "Bestsellers")
    guide.lede("Bestseller section. Handle bestsellers. The row on the homepage, not the label on a card.")
    guide.rows(
        [
            ("Lead", "The first word of the heading. Now, BEST."),
            ("Accent", "The second word. Now, SELLERS."),
            ("Collection", "The products, in that collection’s order. Drag them there to reorder."),
        ]
    )
    guide.note("With no collection on this entry, the site uses the collection bestsellers, or best-sellers.")
    guide.close_page()

    guide.open("Home", "Offers")
    guide.lede("Homepage promotion. One entry is one block. Shopify’s order is the order on the page.")
    guide.rows(
        [
            ("Heading", "The title. A chosen product’s name replaces it."),
            ("Message", "The sentence underneath."),
            ("Button label", "Blank says Shop now."),
            ("Product", "The button opens it. The block uses its photo and name."),
            ("Link", "Used when no product is chosen. Blank is /catalog."),
        ]
    )
    guide.note("Add an entry for a new block. Delete the entry to remove one.")
    guide.close_page()

    guide.open("Home", "Picture and code")
    guide.rows(
        [
            ("Picture", "The photo, when no product is chosen."),
            ("Clip", "A video. It plays only when no product is chosen."),
            ("Collection", "Used when the block works out a discount and no single product is chosen."),
            ("Discount code", "Create the code first. The discounts guide has the steps."),
        ]
    )
    guide.close_page()

    guide.open("Shop", "On every product")
    guide.lede("Settings, Metafields and metaobjects, then Shop. Change the value. Leave the name.")
    guide.rows(
        [
            ("Delivery fee", "The delivery line."),
            ("Return policy", "The returns line. A short line, not the full policy."),
            ("Prices include GST", "The GST line."),
            ("Cash on delivery", "The cash on delivery line."),
        ]
    )
    guide.note("The longer text is under Settings, then Policies. Return and refund policy. Shipping policy.")
    guide.close_page()

    guide.open("Fixed", "Written into the site")
    guide.lede("These do not change from Shopify. Write to hello@craftvanta.com.")
    guide.rows(
        [
            ("Homepage hero", "The opening headline, the line under it, and the two buttons."),
            ("Shop by age", "The age names. Ages on a product still come from that product."),
            ("Trust line", "The moving line of fabric and safety labels."),
            ("First-purchase line", "Use code FIRSTPURCHASE for 40% off."),
            ("FAQ, privacy, terms", "Those pages."),
            ("Menu, footer, lookbook", "The links, and the lookbook."),
        ]
    )
    guide.note("Product rows and offers take about a minute. About and Contact can take longer. Refresh. If the old words remain, email us.")
    guide.close_page()
    guide.save()


def discount_guide():
    guide = Guide(ROOT / "Craftvanta-Bsbasil-Run-a-discount.pdf", "03", "Discounts")
    guide.cover(
        "Discounts",
        [("Run", False), ("a discount", True)],
        "A lower price, or a code. The discount is real only in Shopify.",
        ["The site reads it.", "It does not keep its own list."],
    )
    guide.open("Choose", "Two ways")
    guide.rows(
        [
            ("Sale price", "No code. Set Price and Compare-at on the product."),
            ("Discount code", "A code the Offers section can announce."),
            ("Checkout only", "Create the code and tell the customer. Checkout is Shopify."),
        ]
    )
    guide.y -= 10
    guide._text("NO CODE", ML, guide.y, "Display", 11, INK)
    guide.y -= 28
    guide.steps(
        [
            ("Open the product", "Open each variant that has its own price."),
            ("Set Price", "The amount they pay."),
            ("Set Compare-at", "The old price. It must be higher."),
            ("Clear Compare-at", "That is how the sale ends."),
            ("Save", "Wait a minute. Refresh."),
        ]
    )
    guide.note("Price 799 and Compare-at 999 shows 999 crossed out, and 20% off. You do not type the percentage.")
    guide.close_page()

    guide.open("Code", "Create it")
    guide.steps(
        [
            ("Discounts", "Create discount."),
            ("Choose the type", "Amount off products, amount off order, Buy X get Y, or free shipping."),
            ("Discount code", "Capitals, no spaces. WELCOME10. Customers type it the same way."),
            ("Set the value", "A percentage, or a fixed amount off."),
            ("Choose the products", "Or the collection. The homepage can only show a saving the code includes."),
            ("Set the limits", "Dates, a minimum order, and how many uses. Shopify enforces them."),
            ("Active", "Save. A scheduled code waits. An expired code does nothing."),
        ]
    )
    guide.note("Automatic discount is for checkout only. The homepage needs a code.")
    guide.close_page()

    guide.open("Home", "Put it on the site")
    guide.steps(
        [
            ("Homepage promotion", "Content, Metaobjects, Add entry."),
            ("Write the offer", "Heading. One sentence. The button can stay blank."),
            ("Choose a product", "Or leave it empty and set a link, a picture, or a collection."),
            ("Type the code", "The same spelling, including capitals."),
            ("Save", "It appears under Offers. Delete the entry, or clear the code, to remove it."),
        ]
    )
    guide.note("A code on the product is used only when the homepage block’s own code is empty. If both are filled, the homepage code wins.")
    guide.close_page()

    guide.open("See", "What they see")
    guide.rows(
        [
            ("Offers block", "The heading, the sentence, the button, and a line such as 40% off. Shopify calculates it."),
            ("One product", "A percentage on that product changes the card and the product page. The old price is crossed out."),
            ("Whole order", "Changes the cart. It may not change one product’s price."),
            ("Up to", "A label only. It does not change the price."),
            ("Checkout", "Any active code can be entered there."),
        ]
    )
    guide.note("The moving line, Use code FIRSTPURCHASE for 40% off, is not connected to Discounts. Email hello@craftvanta.com to change it.")
    guide.close_page()

    guide.open("Stop", "End it")
    guide.steps(
        [
            ("Turn the code off", "No longer active, or end it today. The site stops once Shopify rejects it."),
            ("Take it off the homepage", "Delete the Homepage promotion, or clear its code."),
            ("End a sale price", "Clear Compare-at on the product. That is separate from the code."),
        ]
    )
    guide.note("Change the amount, the dates, or the products inside Discounts. The homepage block stays, unless the code, the product, or the sentence changes.")
    guide.y -= 28
    guide._text("IF THE LINE IS BLANK", ML, guide.y, "Display", 11, INK)
    guide.y -= 22
    guide._text("Inactive, not started, expired, spelled differently, or pointed at the wrong product.", ML, guide.y, "Sans", 11, MUTED)
    guide.close_page()
    guide.save()


def _box(guide, x, y, w, h, title, sub, key=False):
    guide._neo(x, y, w, h, fill=YELLOW if key else WHITE, shadow=4)
    guide._text(title, x + 12, y + h - 22, "Display", 12, INK)
    guide._text(sub, x + 12, y + 14, "Sans", 9, MUTED)


def _arrow_h(guide, x1, x2, y, label):
    guide.canvas.setStrokeColorRGB(*rgb(INK))
    guide.canvas.setLineWidth(2)
    guide.canvas.line(x1, y, x2 - 6, y)
    guide.canvas.line(x2 - 11, y + 4, x2 - 6, y)
    guide.canvas.line(x2 - 11, y - 4, x2 - 6, y)
    mid = (x1 + x2) / 2
    width = pdfmetrics.stringWidth(label, "Sans", 8)
    guide.canvas.setFillColorRGB(*rgb(YELLOW))
    guide.canvas.rect(mid - width / 2 - 3, y + 4, width + 6, 11, fill=1, stroke=0)
    guide._text(label, mid - width / 2, y + 6, "Sans", 8, INK)


def _arrow_v(guide, x, y1, y2, label, side=8):
    guide.canvas.setStrokeColorRGB(*rgb(INK))
    guide.canvas.setLineWidth(2)
    top, bottom = max(y1, y2), min(y1, y2)
    guide.canvas.line(x, top, x, bottom + 6)
    guide.canvas.line(x - 4, bottom + 11, x, bottom + 6)
    guide.canvas.line(x + 4, bottom + 11, x, bottom + 6)
    guide._text(label, x + side, (top + bottom) / 2 - 3, "Sans", 8, INK)


def structure_guide():
    guide = Guide(ROOT / "Craftvanta-Bsbasil-How-the-shop-runs.pdf", "04", "Structure")
    guide.cover(
        "Structure",
        [("How the", False), ("shop runs", True)],
        "Where products, code, accounts, and sold-out alerts live.",
        ["Shopify is the shelf.", "Supabase keeps accounts and waitlists."],
    )

    guide.open("Map", "Six places")
    guide.lede("The live shop is six places working together.")
    guide.rows(
        [
            ("Domain", "bsbasil.com. The public address. It points at Vercel."),
            ("Vercel", "The live site. Builds the code. Runs a nightly stock check."),
            ("GitHub", "The website program. Craftvanta keeps this."),
            ("Shopify", "Products, prices, stock, discounts, site words, and checkout."),
            ("Supabase", "Google sign-in accounts, and the Notify me waitlist."),
            ("Resend", "The mail that tells the shop, then the customer, about restocks."),
        ]
    )
    guide.note("There is no separate product spreadsheet. Shopify is the shelf.")
    guide.close_page()

    guide.open("Flow", "A visit")
    guide.steps(
        [
            ("Domain opens Vercel", "Someone types bsbasil.com."),
            ("GitHub pushes to Vercel", "A code change becomes the live site."),
            ("Vercel reads Shopify", "Products, prices, and stock for the pages."),
            ("Vercel checks Supabase", "Sign-in with Google before buy or Notify me."),
            ("Shopify takes payment", "Checkout finishes on Shopify. Payment goes through there."),
        ]
    )
    guide.note("After a save in Shopify, wait about one minute, then refresh the site.")
    guide.close_page()

    guide.open("Alerts", "Sold out")
    guide.lede("When a size or colour is sold out, the product page shows Notify me.")
    guide.steps(
        [
            ("Customer taps Notify me", "They must be signed in so the site has an email."),
            ("Saved in Supabase", "A waiting row is stored for that product and variant."),
            ("Shop gets a mail", "Resend emails the shop that someone wants a restock."),
            ("Stock returns in Shopify", "You raise inventory on the product."),
            ("Nightly check on Vercel", "A scheduled job looks for waiting rows that are back."),
            ("Customer gets a mail", "Resend emails them. The waitlist row is marked notified."),
        ]
    )
    guide.note("You only change stock in Shopify. Craftvanta runs Supabase, Resend, and the nightly check.")
    guide.close_page()

    guide.open("Edit", "What you change")
    guide.rows(
        [
            ("A product or price", "Shopify, then Products. You."),
            ("Stock / sold out", "Shopify inventory. You. Notify me follows from that."),
            ("About, Contact, offers", "Shopify, Content, then Metaobjects. You."),
            ("A discount", "Shopify, then Discounts. You."),
            ("Page look, menus, hero", "GitHub. Craftvanta."),
            ("Domain, Supabase, Resend", "Hosting and alerts. Craftvanta."),
        ]
    )
    guide.note("Write to hello@craftvanta.com when the hero, menus, domain, or alerts need work.")
    guide.close_page()

    guide.open("Picture", "One map")
    guide.lede("Yellow boxes are the ones you touch every day.")
    top = guide.y - 4
    bw, bh, gap = 118, 58, 22
    x1 = ML
    x2 = ML + bw + gap
    x3 = ML + 2 * (bw + gap)
    y_top = top - bh
    y_bot = y_top - 84
    _box(guide, x1, y_top, bw, bh, "Domain", "bsbasil.com")
    _box(guide, x2, y_top, bw, bh, "Vercel", "site · cron", key=True)
    _box(guide, x3, y_top, bw, bh, "Shopify", "shelf · pay", key=True)
    _box(guide, x1, y_bot, bw, bh, "GitHub", "code")
    _box(guide, x2, y_bot, bw, bh, "Supabase", "auth · waitlist")
    _box(guide, x3, y_bot, bw, bh, "Resend", "restock mail")
    _arrow_h(guide, x1 + bw, x2, y_top + bh / 2, "opens")
    _arrow_h(guide, x2 + bw, x3, y_top + bh / 2, "reads")
    # GitHub up into Vercel
    guide.canvas.setStrokeColorRGB(*rgb(INK))
    guide.canvas.setLineWidth(2)
    gx = x1 + bw / 2
    guide.canvas.line(gx, y_bot + bh, gx, y_bot + bh + 20)
    guide.canvas.line(gx, y_bot + bh + 20, x2 + bw / 2, y_bot + bh + 20)
    guide.canvas.line(x2 + bw / 2, y_bot + bh + 20, x2 + bw / 2, y_top)
    guide.canvas.line(x2 + bw / 2 - 4, y_top + 5, x2 + bw / 2, y_top)
    guide.canvas.line(x2 + bw / 2 + 4, y_top + 5, x2 + bw / 2, y_top)
    guide.canvas.setFillColorRGB(*rgb(YELLOW))
    guide.canvas.rect(gx + 8, y_bot + bh + 22, 30, 11, fill=1, stroke=0)
    guide._text("push", gx + 12, y_bot + bh + 24, "Sans", 8, INK)
    # Vercel down to Supabase
    _arrow_v(guide, x2 + bw / 2 + 18, y_top, y_bot + bh, "auth", side=8)
    # Supabase to Resend
    _arrow_h(guide, x2 + bw, x3, y_bot + bh / 2, "mail")
    guide.y = y_bot - 28
    guide.note("Shopify holds the shelf. Supabase holds accounts and Notify me. Resend sends the mail.")
    guide.close_page()
    guide.save()


if __name__ == "__main__":
    product_guide()
    content_guide()
    discount_guide()
    structure_guide()
