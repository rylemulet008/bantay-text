# BantayInvestment Scam Texts 🛡️

Web + AI app: paste a finance/investment text message (English, Tagalog/Taglish, Bisaya) and get **Scam / Suspicious / Safe**.

## Run locally
```bash
pip install -r requirements.txt
python -m bantay.data_gen      # creates data/synthetic_investment_sms.csv
python train_model.py          # trains + saves model/bantay_model.joblib
streamlit run app.py
```
Optional Gemini explanations: copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add your key. The app works without it.

## Deploy (Streamlit Community Cloud)
1. Push this folder to a GitHub repo (the real `secrets.toml` is git-ignored).
2. share.streamlit.io -> New app -> pick repo, branch, `app.py`.
3. App settings -> Secrets -> paste `GEMINI_API_KEY = "..."` (optional).
4. If `model/` isn't committed, the app trains itself on first load.

## Structure
- `app.py` - UI
- `bantay/data_gen.py` - synthetic dataset generator
- `bantay/rules.py` - red-flag rules (guaranteed returns, OTP, fees, recruitment, links...)
- `bantay/ml.py` - TF-IDF + Logistic Regression
- `bantay/llm.py` - optional Gemini explanation (PII masked)
- `data/REAL_DATA_SOURCES.md` - official Philippine sources + how to build `real_labeled.csv`

## Honest limits
Synthetic data is easy, so its test score (F1 1.0) is NOT real-world accuracy. Add real labeled messages and report that score in your documentation. Person-to-person messages that ask for money by e-wallet (e.g. a relative asking you to GCash tuition) can land in "Suspicious" because they look like pay-first scams; the tool can't know who you trust. It gives an estimate only. The Gemini model name (`gemini-2.5-flash`) is configurable in secrets in case Google retires it.
