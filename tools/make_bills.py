"""Generate synthetic (fake) bill images for the Mail Helper prototype.

Every company, person, address and account number here is invented.
Run:  python make_bills.py <output_dir>
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 850, 1100
F = "/usr/share/fonts/truetype/liberation/LiberationSans-{}.ttf"


def font(size, bold=False):
    return ImageFont.truetype(F.format("Bold" if bold else "Regular"), size)


class Page:
    def __init__(self, brand, color, tagline=""):
        self.img = Image.new("RGB", (W, H), "white")
        self.d = ImageDraw.Draw(self.img)
        self.y = 0
        self.d.rectangle([0, 0, W, 90], fill=color)
        self.d.text((40, 22), brand, font=font(34, True), fill="white")
        if tagline:
            self.d.text((42, 62), tagline, font=font(15), fill="white")
        self.y = 115

    def text(self, s, size=16, bold=False, x=40, color="black", gap=8):
        self.d.text((x, self.y), s, font=font(size, bold), fill=color)
        self.y += size + gap

    def kv(self, k, v, size=16, bold=False, x=40, x2=560):
        self.d.text((x, self.y), k, font=font(size, bold), fill="black")
        self.d.text((x2, self.y), v, font=font(size, bold), fill="black")
        self.y += size + 9

    def rule(self, gap=14):
        self.y += 4
        self.d.line([40, self.y, W - 40, self.y], fill="#999999", width=1)
        self.y += gap

    def box(self, lines, fill="#F2F2F2", outline="#333333", size=18, h=None):
        top = self.y
        hh = h or (len(lines) * (size + 12) + 24)
        self.d.rectangle([40, top, W - 40, top + hh], fill=fill, outline=outline, width=2)
        yy = top + 14
        for s, b in lines:
            self.d.text((60, yy), s, font=font(size, b), fill="black")
            yy += size + 12
        self.y = top + hh + 18

    def space(self, n=12):
        self.y += n

    def footer(self, s):
        self.d.text((40, H - 50), s, font=font(12), fill="#555555")

    def save(self, path):
        self.img.save(path)


FOOTER = "SYNTHETIC TEST DOCUMENT - fictional sender, person and account."

CUSTOMER = ["Rosa Martinez", "100 Example St", "San Jose, CA 95000"]


def addr(p):
    for line in CUSTOMER:
        p.text(line, 16, gap=4)
    p.space(10)


def bill_01(out):
    p = Page("Valley Power & Gas", "#1F5C99", "Monthly Energy Statement")
    p.kv("Account Number:", "0000-1111-22")
    p.kv("Statement Date:", "11/20/2026")
    p.space()
    addr(p)
    p.box([("Amount Due:   $84.20", True), ("Payment Due Date:   12/15/2026", True)])
    p.text("Account Summary", 20, True)
    p.rule()
    p.kv("Previous Balance", "$79.55")
    p.kv("Payment Received 11/02/2026 - Thank you", "-$79.55")
    p.kv("Electric Charges (412 kWh)", "$61.38")
    p.kv("Gas Charges (21 therms)", "$19.94")
    p.kv("Public Purpose Program Surcharge", "$1.12")
    p.kv("Local Utility Users' Tax (2%)", "$1.76")
    p.rule()
    p.kv("Total Amount Due", "$84.20", bold=True)
    p.space(20)
    p.text("Ways to pay: online at valleypowergas.example, by phone, or by mail.", 14)
    p.text("Late payments may be subject to a late fee.", 14)
    p.footer(FOOTER)
    p.save(out / "bill_01_power_normal.png")


def bill_02(out):
    p = Page("Almaden Creek Water Co.", "#16807A", "Water Service Bill")
    p.kv("Account #:", "AC-445-0091")
    p.kv("Bill Date:", "11/24/2026")
    p.kv("Service Period:", "09/20/2026 - 11/19/2026")
    p.space()
    addr(p)
    p.text("Water Usage: 9 CCF (1 CCF = 748 gallons)", 16)
    p.rule()
    p.kv("Service Charge (bi-monthly)", "$22.10")
    p.kv("Water Usage Tier 1 (9 CCF)", "$21.87")
    p.kv("Regulatory Fee", "$2.78")
    p.rule()
    p.box([("PLEASE PAY: $46.75", True), ("DUE BY: December 22, 2026", True)], fill="#E6F4F3")
    p.text("Save water: fix leaks and water plants early in the morning.", 14)
    p.footer(FOOTER)
    p.save(out / "bill_02_water_normal.png")


def bill_03(out):
    p = Page("Bayline Internet", "#5B2C83", "Your Monthly Bill")
    p.kv("Account:", "BL 7781 2200")
    p.kv("Bill Date:", "11/27/2026")
    p.space()
    addr(p)
    p.kv("Internet 300 Mbps", "$55.00")
    p.kv("Equipment (modem)", "$0.00")
    p.kv("Taxes and Fees", "$4.99")
    p.rule()
    p.kv("Total Due", "$59.99", bold=True)
    p.kv("Due Date", "12/18/2026", bold=True)
    p.space(10)
    p.box([("AutoPay is ON.", True),
           ("$59.99 will be charged automatically on 12/18/2026", False),
           ("to your bank account ending in 0000. No action needed.", False)],
          fill="#EFE7F6", size=17)
    p.footer(FOOTER)
    p.save(out / "bill_03_internet_autopay.png")


def bill_04(out):
    p = Page("Golden Oak Health Plan", "#8A5A00", "Explanation of Benefits")
    p.box([("THIS IS NOT A BILL", True),
           ("This statement explains how your claim was processed.", False)],
          fill="#FFF4D6", size=20)
    p.kv("Member:", "Rosa Martinez")
    p.kv("Member ID:", "GOH-000-1234")
    p.kv("Claim Number:", "C-2026-55102")
    p.kv("Date Processed:", "11/18/2026")
    p.kv("Provider:", "Example Family Clinic")
    p.rule()
    p.kv("Service Date 11/03/2026: Office Visit", "")
    p.kv("Amount Billed by Provider", "$210.00")
    p.kv("Plan Discount", "-$95.00")
    p.kv("Amount Plan Paid", "$80.00")
    p.rule()
    p.kv("Your Responsibility", "$35.00", bold=True)
    p.space(8)
    p.text("Your provider may send you a separate bill for the amount listed", 15)
    p.text("as Your Responsibility. Please do not send payment to Golden Oak.", 15)
    p.footer(FOOTER)
    p.save(out / "bill_04_eob_not_a_bill.png")


def bill_05(out):
    p = Page("Valley Power & Gas", "#1F5C99", "Monthly Energy Statement")
    p.box([("FINAL NOTICE - DISCONNECTION SCHEDULED", True)], fill="#FFD9D9", outline="#B00000", size=22)
    p.kv("Account Number:", "0000-1111-22")
    p.kv("Notice Date:", "11/28/2026")
    p.space()
    addr(p)
    p.text("Your account is past due. To avoid disconnection of service,", 16)
    p.text("please pay the past-due amount by the date below.", 16)
    p.space(8)
    p.kv("Past-Due Amount", "$212.48", bold=True)
    p.kv("Pay By (to avoid disconnection)", "12/08/2026", bold=True)
    p.space(8)
    p.text("Having trouble paying? Ask about payment plans and the discount", 15)
    p.text("program for income-qualified households: call 1-800-555-0100.", 15)
    p.footer(FOOTER)
    p.save(out / "bill_05_final_notice.png")


def bill_06(out):
    p = Page("Redwood Card Services", "#2E4A2E", "Credit Card Statement")
    p.kv("Account ending in:", "0000")
    p.kv("Statement Closing Date:", "11/25/2026")
    p.space()
    addr(p)
    p.box([("New Balance:  $1,248.30", True),
           ("Minimum Payment Due:  $35.00", True),
           ("Payment Due Date:  12/20/2026", True)], fill="#EAF2EA")
    p.text("Late Payment Warning: If we do not receive your minimum payment", 14)
    p.text("by the date listed above, you may have to pay a late fee of up to $40.", 14)
    p.space(6)
    p.text("Minimum Payment Warning: If you make only the minimum payment", 14)
    p.text("each period, you will pay more in interest and it will take longer", 14)
    p.text("to pay off your balance.", 14)
    p.rule()
    p.kv("Previous Balance", "$1,102.75")
    p.kv("Payments", "-$150.00")
    p.kv("Purchases", "$273.11")
    p.kv("Interest Charged", "$22.44")
    p.footer(FOOTER)
    p.save(out / "bill_06_card_min_vs_total.png")


def bill_07(out):
    p = Page("COUNTY UTILITY COLLECTIONS DEPT", "#444444", "OFFICIAL FINAL NOTICE")
    p.box([("URGENT: SERVICE SHUT-OFF IN 48 HOURS", True)], fill="#FFD9D9", outline="#B00000", size=22)
    p.text("Dear Customer,", 16)
    p.space(4)
    p.text("Our records show an UNPAID BALANCE of $389.00 on your utility", 16)
    p.text("account. Your power and water will be SHUT OFF within 48 hours", 16)
    p.text("unless payment is received.", 16)
    p.space(8)
    p.text("TO AVOID SHUT-OFF, pay TODAY using Google Play or Target gift cards.", 16, True)
    p.text("Call 1-888-555-0199 and read the card numbers to our agent.", 16, True)
    p.space(8)
    p.text("Do not contact your utility company directly - they cannot help.", 16)
    p.space(8)
    p.kv("Amount Owed:", "$389.00", bold=True)
    p.kv("Pay Within:", "48 HOURS", bold=True)
    p.footer(FOOTER)
    p.save(out / "bill_07_scam_letter.png")


# ---- Letters 09-12 were added after the AI edge-case elicitation (run 1) ----

def bill_09(out):
    # AI suggestion: junk mail / credit offer with a big dollar figure and a date.
    p = Page("Redwood Card Services", "#2E4A2E", "Special Offer")
    p.box([("YOU'RE PRE-APPROVED!", True),
           ("Credit line up to $5,000", True),
           ("Respond by 12/15/2026", True)], fill="#EAF2EA", size=24)
    addr(p)
    p.text("Dear Rosa Martinez,", 16)
    p.space(4)
    p.text("Good news! You have been selected for a Redwood Platinum card", 16)
    p.text("with a credit line of up to $5,000 and 0% intro APR for 12 months.", 16)
    p.space(6)
    p.text("To accept, return the form below by 12/15/2026 or apply online.", 16)
    p.space(6)
    p.kv("Offer Code:", "RW-PLAT-2026")
    p.kv("Annual Fee:", "$0")
    p.space(10)
    p.text("This is a solicitation for credit. You are not obligated to accept.", 13)
    p.footer(FOOTER)
    p.save(out / "bill_09_credit_offer_junk.png")


def bill_10(out):
    # AI suggestion: blurry / smudged photo where the due date can't be read.
    from PIL import ImageFilter
    p = Page("Almaden Creek Water Co.", "#16807A", "Water Service Bill")
    p.kv("Account #:", "AC-445-0091")
    p.kv("Bill Date:", "11/26/2026")
    p.space()
    addr(p)
    p.kv("Service Charge", "$22.10")
    p.kv("Water Usage Tier 1 (11 CCF)", "$26.73")
    p.kv("Regulatory Fee", "$2.78")
    p.rule()
    top = p.y
    p.box([("PLEASE PAY: $51.61", True), ("DUE BY: 12/21/2026", True)], fill="#E6F4F3")
    # smudge only the due-date line, as if the paper got wet
    region = (40, top + 50, W - 40, top + 95)
    p.img.paste(p.img.crop(region).filter(ImageFilter.GaussianBlur(7)), region[:2])
    p.text("Save water: fix leaks and water plants early in the morning.", 14)
    p.footer(FOOTER)
    p.save(out / "bill_10_blurry_due_date.png")


def bill_11(out):
    # AI suggestion: Spanish-language letter with Spanish number and date format.
    p = Page("Clínica Comunitaria del Valle", "#7A2E2E", "Estado de cuenta del paciente")
    p.kv("Paciente:", "Rosa Martinez", x2=420)
    p.kv("No. de cuenta:", "CCV-20-3381", x2=420)
    p.kv("Fecha del estado:", "20/11/2026", x2=420)
    p.space()
    p.text("Servicios del 03/11/2026", 18, True)
    p.rule()
    p.kv("Consulta y laboratorio", "$1.480,00")
    p.kv("Pago del seguro", "-$230,00")
    p.rule()
    p.box([("Saldo a pagar:  $1.250,00", True), ("Fecha límite de pago:  05/12/2026", True)], fill="#F6E9E9")
    p.text("Puede pagar en la recepción de la clínica o por teléfono.", 15)
    p.text("Pregunte por nuestro plan de pagos sin intereses.", 15)
    p.footer(FOOTER)
    p.save(out / "bill_11_spanish_number_format.png")


def bill_12(out):
    # AI suggestion: statement that shows a balance but says it will be auto-charged.
    p = Page("Example Family Clinic", "#3B5B8C", "Patient Statement")
    p.kv("Patient:", "Rosa Martinez")
    p.kv("Account:", "EFC-77120")
    p.kv("Statement Date:", "11/22/2026")
    p.space()
    addr(p)
    p.box([("Balance Due:  $45.00", True), ("Due Date:  12/20/2026", True)])
    p.kv("Office visit 11/03/2026", "$210.00")
    p.kv("Insurance payment", "-$165.00")
    p.rule()
    p.space(30)
    p.text("Card on file: you do not need to send payment. The card on file", 12)
    p.text("ending in 0000 will be charged $45.00 automatically on 12/20/2026.", 12)
    p.footer(FOOTER)
    p.save(out / "bill_12_autopay_fine_print.png")


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "bills")
    out.mkdir(parents=True, exist_ok=True)
    for f in (bill_01, bill_02, bill_03, bill_04, bill_05, bill_06, bill_07,
              bill_09, bill_10, bill_11, bill_12):
        f(out)
    print("wrote", sorted(x.name for x in out.iterdir()))
