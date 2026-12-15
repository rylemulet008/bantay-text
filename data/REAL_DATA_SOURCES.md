# Real data sources (Philippine official / government)

**Important:** I could not find a ready-made, labeled SMS dataset published by a Philippine
agency. Official sites publish *advisories and warnings* (entity names, scheme descriptions,
red flags). You turn those into labeled rows in `data/real_labeled.csv`
(columns: `text,label,language,source,source_url,date_collected`).

## Scam-side sources (label = `scam`)
Status: **Opened** = I opened the page on 2026-12-15 and read it. **Unchecked** = seen in search results only (the site blocks automated access, so open it yourself before citing).

| Source | What it gives you | URL | Status |
|---|---|---|---|
| SEC Philippines - Advisories 2024 listing | Dated "NOT TO INVEST / NOT AUTHORIZED TO SOLICIT INVESTMENT" advisories naming entities | https://sec.gov.ph/category/advisories-2024 | Opened |
| SEC advisory: "Double Your Money" (DYM) schemes, posted 1 Apr 2022 | Describes DYM pitches: doubling money in one month, income from referrals, Ponzi traits | https://sec.gov.ph/?p=103529 | Opened |
| SEC advisory: ALIGN ASSETS, posted 25 Mar 2021 | Crypto "trading bot" pitch: guaranteed 3% daily ROI, referral bonuses. Report scams to epd@sec.gov.ph | https://sec.gov.ph/?p=94828 | Opened |
| National Privacy Commission: interagency group on smishing and text spam (6 Dec 2021) | Official statement on texts luring Filipinos into spurious investment schemes and fake jobs; names the CICC as the complaint hub | https://privacy.gov.ph/interagency-group-vows-to-catch-scammers-behind-smishing-text-spams/ | Opened |
| SEC main advisories list | Full list of advisories (the 2024 link above is one year of it) | https://www.sec.gov.ph/investors-education-and-information/advisories | Unchecked |
| BSP - fraud types page (smishing, phishing, vishing, quishing) | Short descriptions of each text-scam type | https://www.bsp.gov.ph/SitePages/FinancialStability/BSPVerifier.aspx | Unchecked |
| BSP - Protect Yourself from Fraud and Scam (PDF primer) | Smishing / phishing / vishing definitions and examples | https://www.bsp.gov.ph/Media_and_Research/Primers%20Faqs/Protect_yourself_from_Fraud_and_Scam.pdf | Unchecked |

The NPC site states that its content is in the public domain unless otherwise stated.

## Safe-side sources (label = `safe`)
- **Official awareness text** from SEC and BSP (investor-education pages, "do's and don'ts", BSP consumer reminders). These are legitimate finance messages that talk about investing/OTP *without* scamming.
- **Your own legitimate transactional SMS** (bank, e-wallet, SSS, Pag-IBIG, brokerage). Redact names, account numbers, phone numbers and OTPs before saving.
- **Consented messages from classmates/friends** who confirm they are legitimate (redacted the same way).

## How to build rows
1. Open an advisory and rewrite the *pitch* it describes as a short message (e.g. "Earn 30% monthly, guaranteed, recruit friends for bonus"). Mark `source_url` with the advisory link and put `scam`.
2. If you personally received a scam text, paste it (with phone numbers/links redacted).
3. Add equal numbers of `safe` rows so the classes stay balanced; include hard negatives (legit messages that mention "investment" or "returns").
4. Run `python train_model.py`. Real rows are used automatically and the app's "How it works" tab will show `real_rows`.

## Notes
- Cite each source in your documentation. Under the Philippine IP Code, works of the government are generally not copyrighted, but approval may be needed for profit use. For a class project this is fine; double-check if you plan to publish commercially.
- Source pages change. Re-open every link marked Unchecked (and re-check the rest) before you submit.
- Never store real victims' personal data.
