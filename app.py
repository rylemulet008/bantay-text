"""BantayInvestment Scam Texts - Streamlit app: paste a finance-related text, get Scam / Safe."""
import os

import streamlit as st

from bantay import llm, rules
from bantay.ml import load_model, scam_probability

st.set_page_config(page_title="BantayInvestment Scam Texts", page_icon="🛡️", layout="centered")

EXAMPLES = {
    "Investment scam (Taglish)": "Mag-invest ka lang ng P5,000 at kikita ka ng P25,000 sa loob ng 7 araw! Garantisado, walang risk. Mag-GCash na sa 09171234567. Limited slots lang!",
    "Bank phishing (English)": "BPI ALERT: Unusual activity on your account. It will be suspended in 24 hours. Verify now: bit.ly/482913",
    "Investment scam (Bisaya)": "Pag-invest lang og P2,000 ug makakuha ka og P10,000 sulod sa 5 ka adlaw! Garantisado, walay risk. Dali na, limitado ra ang slots!",
    "Safe bank notice": "BDO: Cash-in of PHP 1,500 successful. Your new balance is PHP 4,320. Ref no. 482913745. Never share your OTP or password with anyone.",
    "Safe SEC reminder": "SEC reminder: Check if an investment is registered before you invest. Visit sec.gov.ph. High returns usually mean high risk.",
}


@st.cache_resource(show_spinner="Loading detector...")
def get_model():
    return load_model()


def get_secret(name, default=None):
    try:
        return st.secrets[name]
    except Exception:
        return os.environ.get(name, default)


def verdict_for(score):
    if score >= 0.65:
        return "SCAM", "error", "🚨 Likely SCAM"
    if score >= 0.40:
        return "SUSPICIOUS", "warning", "⚠️ Suspicious - verify before acting"
    return "SAFE", "success", "✅ Looks SAFE"


st.title("🛡️ BantayInvestment Scam Texts")
st.caption("Paste a finance or investment text message. We check it for scam patterns in English, Tagalog/Taglish and Bisaya.")

tab_check, tab_how = st.tabs(["Check a message", "How it works"])

with tab_check:
    st.session_state.setdefault("msg", "")
    choice = st.selectbox("Try an example", ["(none)"] + list(EXAMPLES))
    if choice != "(none)" and st.session_state.get("last_choice") != choice:
        st.session_state["msg"] = EXAMPLES[choice]
    st.session_state["last_choice"] = choice

    text = st.text_area("Text message", key="msg", height=150,
                        placeholder="Paste the SMS / chat message here...")
    st.caption("Tip: don't paste your own OTPs, passwords or account numbers.")
    use_ai = st.checkbox("Also get an AI explanation (Gemini)", value=False,
                         disabled=not get_secret("GEMINI_API_KEY"),
                         help="Needs GEMINI_API_KEY in Streamlit secrets. Phone numbers are masked before sending.")

    if st.button("Check message", type="primary", use_container_width=True):
        if not text.strip():
            st.warning("Please paste a message first.")
        else:
            model = get_model()
            ml_p = scam_probability(model, text)
            rule = rules.analyze(text)
            final = round(0.55 * ml_p + 0.45 * rule["score"], 3)
            if rule["score"] >= 0.85 or ml_p >= 0.9:
                final = max(final, 0.65)
            code, kind, label = verdict_for(final)
            getattr(st, kind)(f"**{label}**  \nRisk score: **{final:.0%}**")
            st.progress(min(1.0, final))

            c1, c2 = st.columns(2)
            c1.metric("ML model", f"{ml_p:.0%}")
            c2.metric("Red-flag rules", f"{rule['score']:.0%}")

            if rule["flags"]:
                st.subheader("Red flags found")
                for f in rule["flags"]:
                    with st.expander(f"🚩 {f['label']}"):
                        st.write(f["why"])
            if rule["safe_signals"]:
                st.subheader("Reassuring signs")
                for s in rule["safe_signals"]:
                    st.write(f"✔️ {s['label']}")

            if use_ai:
                try:
                    with st.spinner("Asking Gemini..."):
                        st.subheader("AI explanation")
                        st.write(llm.explain(text, code, rule["flags"], get_secret("GEMINI_API_KEY"),
                                             get_secret("GEMINI_MODEL", llm.DEFAULT_MODEL)))
                except Exception as e:
                    st.info(f"AI explanation unavailable right now ({type(e).__name__}). The detector result above still stands.")

            st.subheader("What to do next")
            st.markdown(
                "- Don't click links, send money, or share your OTP.\n"
                "- Check the company in the [SEC advisories](https://www.sec.gov.ph/investors-education-and-information/advisories).\n"
                "- Check a bank/e-wallet message through its official app or hotline, not the text.\n"
                "- Report investment scams to the SEC: epd@sec.gov.ph"
            )
    st.caption("This tool gives an estimate, not a legal or financial ruling. When unsure, verify with the SEC or BSP.")

with tab_how:
    st.markdown(
        """
**Two checks, one score**
1. **ML model**: TF-IDF word + character n-grams with Logistic Regression, trained on synthetic Taglish/English/Bisaya texts plus any real labeled data in `data/real_labeled.csv`.
2. **Red-flag rules**: guaranteed returns, "double your money", fees to release earnings, OTP requests, recruitment commissions, urgency, shortened links, bank-impersonation openers. Based on SEC and BSP public warnings.
3. **Gemini (optional)**: explains the verdict in the message's language. The SMS is treated as untrusted data.

Final score = 55% ML + 45% rules.
        """
    )
    try:
        import json
        from bantay.ml import METRICS_PATH
        m = json.loads(METRICS_PATH.read_text())
        st.metric("Held-out template F1", m["heldout_template_f1"])
        st.caption(f"{m['rows']} training rows ({m['real_rows']} real). Evaluated on message templates the model never saw.")
    except Exception:
        pass
