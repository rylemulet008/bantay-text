"""Rule-based red-flag engine (English / Tagalog / Bisaya)."""
import re

I = re.I
NEG = r"(do not|don't|never|huwag|wag|ayaw|dili)"

# (id, label, regex, weight, explanation)
RULES = [
    ("guaranteed", "Guaranteed / no-risk claim",
     r"(guarantee|garantisado|guaranteed|no risk|zero risk|walang risk|walay risk|walang lugi|walay lugi|sure win|sure na sure|sure na kaayo|100% profit|risk[- ]free|sigurado(?:\s+gyud)?\b)", 3.0,
     "Real investments always carry risk. SEC says promises of high returns with little or no risk are a scam sign."),
    ("high_return", "Unrealistic return or 'double your money'",
     r"(\d+\s?%\s*(?:per|every|kada|matag|weekly|monthly|daily)|\bdouble\s+(?:your\s+)?(?:money|pera|kwarta|investment|income|it\b|in\s+\d)|doblehon|\bi-?double\b|turn\s+[\w₱,\.]+\s+into|kikita ka ng|makakuha ka og|tubo kada|tubo matag)", 3.0,
     "Very high fixed returns in days or weeks are typical of Ponzi-style schemes."),
    ("fee_to_release", "Fee required to release earnings or prize",
     r"((processing|release|tax|unlock|claim)\s+fee|fee\s+(?:para|aron|to)\s+(?:ma-?)?release|magbayad.*fee|pay\s+(?:a\s+)?(?:processing|tax))", 3.0,
     "Legit institutions do not ask you to pay first so you can receive your money."),
    ("otp_request", "Asks you to send / confirm your OTP or password",
     r"(send|give|provide|enter|confirm|verify|ibigay|ihatag|ilagay|i-?verify)\W+(?:\w+\W+){0,4}(otp|password|pin)\b", 3.0,
     "No bank, e-wallet or regulator asks for your OTP or password by text."),
    ("recruitment", "Recruitment / referral commission",
     r"(recruit|invite\s+\w+\s+friends|invite your friends|mag-?invite|pag-?imbitar|referral|commission|extra commission)", 2.0,
     "Income that depends on recruiting others is a pyramid / Ponzi pattern."),
    ("pay_first", "Asks for money via e-wallet before anything else",
     r"(send|padala|pagpadala|mag-?gcash|pay\w*|deposit|magdeposit|pag-?deposit)\W+(?:\w+\W+){0,6}(gcash|maya|paymaya|09\d{9})|(gcash|maya)\s*(?:to\s*)?09\d{9}", 2.0,
     "Sending money to a personal mobile number is not a regulated investment channel."),
    ("urgency", "Urgency / limited slots pressure",
     r"(limited slots|limitado ra|slots (?:run|are)|act now|hurry|last chance|bilisan|dali na|wag palampasin|konti na lang ang slots|spots are limited|within 24 hours|in 24 hours|mag-message na dayon|dm now|pm mo na)", 1.5,
     "Pressure tactics are used to stop you from checking."),
    ("prize", "Unexpected selection / prize",
     r"(congratulations|congrats|napili ka|selected for|you(?:'ve| have) won)", 1.5,
     "You cannot be 'selected' for an investment you never applied to."),
    ("registration_claim", "Unverifiable 'we are SEC registered' claim",
     r"(sec[- ]registered (?:daw|gyud)|we are sec registered|registered daw|legit kami|100% legit|legit gyud|trusted investment)", 1.5,
     "SEC company registration alone does NOT authorize investment-taking. Verify at sec.gov.ph."),
    ("crypto_bot", "Crypto / forex / trading-bot pitch",
     r"(crypto|forex|trading bot|ai bot|bitcoin|signals)", 1.0,
     "These are heavily used in unregistered schemes. Check the SEC advisories list."),
    ("payout_proof", "Relies on testimonials / payout proofs",
     r"(payout proof|proof sa group|naay proof|testimonial|members earn|kumikita kada|kita matag)", 1.5,
     "Testimonials are not evidence. SEC lists focusing on testimonials as a warning sign."),
    ("account_threat", "Account suspension / verify-now threat",
     r"(suspend|ma-?block|hindi ma-block|on hold|naka-hold|will be (?:blocked|closed)|unusual (?:activity|transaction)|kahina-hinalang|kadudahang)", 2.0,
     "Classic phishing (smishing) opener impersonating a bank or e-wallet."),
    ("quick_return", "Promises your money back multiplied within days",
     r"(\b\d+\s?k\s+(?:balik|back)\b|balik\s+(?:in|sa loob|sulod)|\bin\s+\d+\s+days\b.*(?:balik|return|profit)|\bbalik\s+(?:ng\s+)?[₱p]?\d)", 2.5,
     "Turning a small amount into a much larger one in days is not how real investments work."),
    ("task_group", "Chat-group / paid-for-simple-tasks hook",
     r"(like(?:ng)?\s+videos|telegram|t\.me/|whatsapp group|viber group)", 1.5,
     "Scammers move victims to private chat groups and ask for an upfront deposit."),
    ("passive_income", "Easy 'passive income' promise",
     r"(passive income|extra income|dugang kita|kumita ng|bawi agad|maliit na puhunan|small capital|gamay ra ang puhunan)", 1.0,
     "Easy-money framing is a common hook."),
]

SAFE_SIGNALS = [
    ("risk_disclosure", "Mentions investment risk / no guarantee",
     r"(investments? (?:carry|involve) risk|not a guarantee|high returns? (?:usually )?mean high risk|mag-?ingat sa mga investment|amping sa mga investment|babala|pasidaan|warning:)"),
    ("never_share", "Warns not to share OTP / password",
     NEG + r"\W+(?:\w+\W+){0,3}(share|give|ibigay|ihatag|ipaambit|ask)\W+(?:\w+\W+){0,3}(otp|password|pin|credentials)"),
    ("official_channel", "Points to official app, branch or hotline",
     r"(official (?:app|website|channel|hotline)|your branch|sa branch|sa luyo sa card|likod ng card|back of your card|authorized channels)"),
    ("reference_no", "Contains a transaction reference number",
     r"\bref(?:erence)?\.?\s*(?:no\.?|number)?\s*\d{6,}"),
    ("verify_sec", "Tells you to verify registration with SEC",
     r"(verify|check|alamin|susiha)\W+(?:\w+\W+){0,8}(sec|registered|rehistrado)"),
]

URL_RE = re.compile(r"(https?://\S+|www\.\S+|\b(?:bit\.ly|tinyurl\.com|t\.co|shorturl\.at)/\S+|\b[\w-]+\.(?:xyz|top|icu|site|online|link|info)\b\S*)", I)
SHORTENER_RE = re.compile(r"(bit\.ly|tinyurl|t\.co|shorturl|\.xyz|\.top|\.icu)", I)


def analyze(text: str) -> dict:
    flags, safe = [], []
    t = text or ""
    negated_otp = re.search(NEG + r"\W+(?:\w+\W+){0,3}(share|give|ibigay|ihatag|ipaambit)", t, I)
    total = 0.0
    for rid, label, rx, w, why in RULES:
        if rid == "otp_request" and negated_otp:
            continue
        if re.search(rx, t, I):
            flags.append({"id": rid, "label": label, "weight": w, "why": why})
            total += w
    urls = [u for u in URL_RE.findall(t) if ".gov.ph" not in u.lower()]
    if urls:
        w = 2.5 if any(SHORTENER_RE.search(u) for u in urls) else 1.5
        flags.append({"id": "link", "label": "Contains a link (BSP: banks don't send clickable links in SMS)",
                      "weight": w, "why": "Shortened or odd-domain links often lead to fake login or payment pages."})
        total += w
    for sid, label, rx in SAFE_SIGNALS:
        if re.search(rx, t, I):
            safe.append({"id": sid, "label": label})
    if ".gov.ph" in t.lower():
        safe.append({"id": "gov_domain", "label": "References an official .gov.ph site"})
    score = max(0.0, min(1.0, total / 6.0) - min(0.3, 0.12 * len(safe)))
    return {"score": round(score, 3), "flags": flags, "safe_signals": safe}
