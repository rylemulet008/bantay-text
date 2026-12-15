"""Synthetic dataset generator for BantayInvestment Scam Texts.

All company names, numbers and links are INVENTED. Texts are template-based
(English / Tagalog-Taglish / Bisaya) with random noise (typos, casing, emojis).
Each row keeps a `template_id` so evaluation can hold out whole templates.
"""
import argparse
import csv
import random
from pathlib import Path

NAMES = ["GoldenPeso Capital", "SkyVault Trading", "MabuhayCoin", "Kita365 Hub",
         "AlphaBayanihan Fund", "PesoRocket Club", "LuzonGain Network",
         "BisayaBull FX", "TigerCrypto PH", "SunriseWealth Circle"]
BANKS = ["BPI", "BDO", "Metrobank", "UnionBank", "GCash", "Maya", "Landbank"]
PEOPLE = ["Maria Santos", "Juan Dela Cruz", "Ana Reyes", "Mark Villanueva", "Liza Ramos"]
STOCKS = ["ALI", "SM", "AC", "BDO", "JFC"]
MONTHS = ["January", "March", "June", "August", "October", "December"]
PERIODS = {"en": ["day", "week", "month"], "tl": ["araw", "linggo", "buwan"],
           "bis": ["adlaw", "semana", "bulan"]}
EMOJI = ["💰", "🔥", "📈", "🤑", "✅", "🚀"]

SCAM = {
    "en": [
        "Invest {amt} today and earn {pct}% every {period}! Guaranteed, no risk. Send via GCash to {num}. Limited slots only!",
        "Double your money in {days} days! Join our {name} investment group. Message us now before slots run out.",
        "Congratulations! You are selected for the {name} crypto trading program. Deposit {amt} and receive {big} in {days} days. Click {link}",
        "Earn passive income! Recruit {n} friends and get a {amt} bonus. Be part of the {name} family. Guaranteed profit.",
        "{name} Trading Bot: 100% profit guaranteed, minimum investment {amt}. Withdraw anytime. DM now.",
        "URGENT: Your investment account is on hold. Pay a processing fee of {amt} to release your {big} earnings. {link}",
        "We are SEC registered! Invest {amt} and get {pct}% weekly. Zero risk, sure win. Send proof of payment to {num}.",
        "{bank} ALERT: Unusual activity on your account. It will be suspended in 24 hours. Verify now: {link}",
        "Hello po, this is {person} from {name}. Our members earn every week and we have payout proofs in our group. Small capital lang, message me if you want to join.",
        "FOREX signals + AI bot. Turn {amt} into {big} this {period}. Spots are limited, send your OTP to confirm your slot.",
        "Your {name} bonus of {big} is ready. Pay the tax fee of {amt} first via Maya {num} to claim it.",
        "Trusted investment! Members get {pct}% return per {period}, paid on time. Invite your friends for extra commission. {link}",
    ],
    "tl": [
        "Mag-invest ka lang ng {amt} at kikita ka ng {big} sa loob ng {days} araw! Garantisado, walang risk. Mag-GCash na sa {num}.",
        "Gusto mo ba ng extra income? Sumali sa {name}. Mag-invite ng {n} kaibigan, may bonus na {amt}. Limited slots lang!",
        "Congrats! Napili ka sa {name} crypto program. Magdeposit ng {amt} para ma-unlock ang {big}. Pindutin: {link}",
        "Double your pera in {days} days! Wag palampasin, sure win ito. PM mo na ako.",
        "Naka-hold ang investment mo. Ibigay ang OTP at magbayad ng {amt} na fee para ma-release ang kita mo. {link}",
        "SEC registered daw kami! Mag-invest ng {amt}, {pct}% ang tubo kada {period}. Walang lugi, sure na sure!",
        "{bank}: May kahina-hinalang transaksyon sa account mo. I-verify agad para hindi ma-block: {link}",
        "Hi po, si {person} ito ng {name}. Lahat ng members kumikita kada {period}, may proof sa group. Maliit na puhunan lang, PM kung interesado.",
        "Kumita ng {big} sa trading bot namin! Puhunan na {amt} lang, bawi agad. Konti na lang ang slots, bilisan mo!",
    ],
    "bis": [
        "Pag-invest lang og {amt} ug makakuha ka og {big} sulod sa {days} ka adlaw! Garantisado, walay risk. Pagpadala sa GCash {num}.",
        "Gusto ka ba og dugang kita? Apil sa {name}. Pag-imbitar og {n} ka higala, makadawat ka og {amt} nga bonus. Dali na, limitado ra ang slots!",
        "Congrats! Napili ka sa {name} crypto program. Pag-deposit og {amt} aron ma-release ang imong {big}. Click {link}",
        "Doblehon nato imong kwarta sulod sa {days} ka adlaw! Sure na ni, walay lugi. Mag-message na dayon.",
        "Naka-hold ang imong investment. Ihatag ang OTP ug pagbayad og {amt} nga fee aron ma-release ang imong kita. {link}",
        "SEC registered gyud mi! Pag-invest og {amt}, {pct}% ang tubo matag {period}. Walay lugi, sure na kaayo!",
        "{bank}: Adunay kadudahang transaksyon sa imong account. I-verify dayon aron dili ma-block: {link}",
        "Hi, ako si {person} gikan sa {name}. Ang tanan members kita matag {period}, naay proof sa group. Gamay ra ang puhunan, PM kung interesado.",
    ],
}

SAFE = {
    "en": [
        "{bank}: You have received {amt} from {person}. Ref {ref}. Never share your OTP or password with anyone.",
        "Your UITF statement for {month} is now available in the mobile app. Investments carry risk; past performance is not a guarantee of future returns.",
        "Reminder: Your Pag-IBIG MP2 contribution of {amt} is due on {date}. Pay only through authorized channels.",
        "{bank}: Cash-in of {amt} successful. Your new balance is {big}. Ref no. {ref}.",
        "SSS: Your contribution for {month} has been posted. Check your account in My.SSS. We never ask for your credentials by text.",
        "BSP advisory: Banks do not send clickable links in SMS. Never share your OTP. Report suspicious messages to your bank.",
        "SEC reminder: Check if an investment is registered before you invest. Visit sec.gov.ph. High returns usually mean high risk.",
        "Your time deposit of {amt} will mature on {date}. Visit your branch or open the official app to choose renewal options.",
        "Dividend of {amt} from {stock} has been credited to your brokerage account on {date}.",
        "Your loan payment of {amt} is due on {date}. Pay at any partner branch or via the official app. Ref {ref}.",
        "Hi, this is {person} from {bank} Wealth. Your scheduled investment plan review is on {date}. Call the hotline at the back of your card to confirm.",
        "{bank}: Your bills payment of {amt} was successful. Ref no. {ref}. If you did not make this transaction, call the number on your card.",
        "Warning: Be careful of investments promising guaranteed returns. Verify the company at sec.gov.ph before investing.",
    ],
    "tl": [
        "Paalala: Ang bayad mo na {amt} sa loan ay due sa {date}. Magbayad sa official app o sa branch. Ref {ref}.",
        "{bank}: Natanggap na ang iyong cash-in na {amt}. Ref no. {ref}. Huwag ibigay ang OTP kahit kanino.",
        "Ang iyong MP2 contribution para sa {month} ay na-post na. Tingnan sa Virtual Pag-IBIG.",
        "Babala: Mag-ingat sa mga investment na nangangako ng garantisadong kita. Alamin kung rehistrado sa SEC bago mag-invest.",
        "{bank}: Matagumpay ang iyong bills payment na {amt}. Ref no. {ref}. Kung hindi ikaw ito, tumawag sa hotline sa likod ng card.",
        "Ang iyong time deposit na {amt} ay mag-mature sa {date}. Pumunta sa branch o buksan ang official app para sa renewal.",
        "Hi, si {person} ito ng {bank}. Naka-schedule ang review ng investment plan mo sa {date}. Tumawag sa official hotline para kumpirmahin.",
    ],
    "bis": [
        "Pahinumdom: Ang imong bayranan nga {amt} due sa {date}. Pagbayad sa official app o sa branch. Ref {ref}.",
        "{bank}: Nadawat na ang imong cash-in nga {amt}. Ref no. {ref}. Ayaw ihatag ang OTP bisan kang kinsa.",
        "Pasidaan: Amping sa mga investment nga nagpasalig og garantisadong kita. Susiha una kung rehistrado sa SEC sa dili pa mag-invest.",
        "{bank}: Malampuson ang imong bills payment nga {amt}. Ref no. {ref}. Kung dili ikaw kini, tawag sa hotline sa luyo sa card.",
        "Ang imong time deposit nga {amt} mag-mature sa {date}. Adto sa branch o ablihi ang official app para sa renewal.",
    ],
}


def money(rng, value):
    return rng.choice(["PHP {:,}", "P{:,}", "₱{:,}", "Php {:,}"]).format(value)


def slots(rng, lang):
    amt = rng.choice([500, 1000, 2000, 3000, 5000, 10000, 20000, 50000])
    return {
        "amt": money(rng, amt), "big": money(rng, amt * rng.choice([2, 3, 5, 10])),
        "pct": rng.choice([10, 20, 30, 50, 100, 200]), "days": rng.choice([3, 5, 7, 10, 15, 30]),
        "n": rng.choice([2, 3, 5, 10]), "name": rng.choice(NAMES), "bank": rng.choice(BANKS),
        "person": rng.choice(PEOPLE), "stock": rng.choice(STOCKS), "month": rng.choice(MONTHS),
        "period": rng.choice(PERIODS[lang]), "ref": str(rng.randint(10**8, 10**9)),
        "date": f"{rng.choice(MONTHS)[:3]} {rng.randint(1, 28)}",
        "num": "09" + "".join(str(rng.randint(0, 9)) for _ in range(9)),
        "link": rng.choice([f"bit.ly/{rng.randint(10**5, 10**6)}", f"tinyurl.com/x{rng.randint(1000, 9999)}",
                            f"https://secure-verify{rng.randint(10, 99)}.xyz/login",
                            f"www.claim-bonus{rng.randint(1, 99)}.top"]),
    }


def noise(rng, text, label):
    if rng.random() < 0.25:
        text = text.lower()
    if rng.random() < 0.12:
        text = text.replace(".", "").replace("!", "")
    if rng.random() < 0.15:
        text = text.replace("GCash", rng.choice(["gcash", "G-Cash", "Gcash"]))
    if rng.random() < 0.2 and len(text) > 20:  # typo: swap two adjacent letters
        i = rng.randint(1, len(text) - 3)
        text = text[:i] + text[i + 1] + text[i] + text[i + 2:]
    if label == "scam" and rng.random() < 0.3:
        text = text + " " + "".join(rng.choices(EMOJI, k=rng.randint(1, 3)))
    return text


def make_rows(n_per_class=1500, seed=42):
    rng = random.Random(seed)
    rows, seen = [], set()
    for label, bank in (("scam", SCAM), ("safe", SAFE)):
        flat = [(lang, i, t) for lang, ts in bank.items() for i, t in enumerate(ts)]
        for k in range(n_per_class):
            lang, i, tmpl = flat[k % len(flat)]
            text = noise(rng, tmpl.format(**slots(rng, lang)), label)
            if text in seen:
                continue
            seen.add(text)
            rows.append({"text": text, "label": label, "language": lang,
                         "template_id": f"{label}-{lang}-{i}", "source": "synthetic"})
    rng.shuffle(rows)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=1500, help="rows per class")
    ap.add_argument("--out", default="data/synthetic_investment_sms.csv")
    a = ap.parse_args()
    rows = make_rows(a.n)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {a.out}")


if __name__ == "__main__":
    main()
