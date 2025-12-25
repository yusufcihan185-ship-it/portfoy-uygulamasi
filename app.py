import streamlit as st
import pandas as pd
import yfinance as yf
import requests

st.set_page_config(page_title="Portföy Takip", layout="wide")

# ------------------ FONKSİYONLAR ------------------

def usd_try():
    try:
        r = requests.get("https://api.exchangerate.host/latest?base=USD&symbols=TRY").json()
        return r["rates"]["TRY"]
    except:
        return 32.0

def get_price(symbol, asset_type):
    try:
        if asset_type in ["ABD Hissesi", "Türk Hissesi"]:
            return yf.Ticker(symbol).history(period="1d")["Close"].iloc[-1]
        if asset_type == "Kripto":
            return yf.Ticker(symbol + "-USD").history(period="1d")["Close"].iloc[-1]
        if asset_type == "Döviz":
            return 1
        if asset_type == "Altın":
            return yf.Ticker("GC=F").history(period="1d")["Close"].iloc[-1]
    except:
        return 0

# ------------------ SESSION STATE ------------------

if "portfolio" not in st.session_state:
    st.session_state.portfolio = []

# ------------------ BAŞLIK ------------------

st.title("📊 Yatırım & Portföy Takip Uygulaması")
st.caption("Türk hisseleri • ABD hisseleri • Kripto • Döviz • Altın • BES")

usdtry = usd_try()

# ------------------ VARLIK EKLE ------------------

st.subheader("➕ Varlık Ekle")

with st.form("add_asset"):
    col1, col2, col3, col4 = st.columns(4)

    asset_type = col1.selectbox(
        "Varlık Türü",
        ["Türk Hissesi", "ABD Hissesi", "Kripto", "Döviz", "Altın", "BES"]
    )

    symbol = col2.text_input("Sembol (THYAO.IS, AAPL, BTC, USD)")
    amount = col3.number_input("Miktar", min_value=0.0, value=1.0)
    buy_price = col4.number_input("Alış Fiyatı", min_value=0.0)

    submitted = st.form_submit_button("Ekle")

    if submitted:
        st.session_state.portfolio.append({
            "Tür": asset_type,
            "Sembol": symbol.upper(),
            "Miktar": amount,
            "Alış": buy_price
        })
        st.success("Varlık eklendi")

# ------------------ PORTFÖY ------------------

st.subheader("📈 Portföy Özeti")

if st.session_state.portfolio:
    df = pd.DataFrame(st.session_state.portfolio)

    prices = []
    values_usd = []

    for i, row in df.iterrows():
        if row["Tür"] == "BES":
            price = row["Alış"]
            value = row["Miktar"]
        else:
            price = get_price(row["Sembol"], row["Tür"])
            value = price * row["Miktar"]

        prices.append(price)
        values_usd.append(value)

    df["Güncel Fiyat (USD)"] = prices
    df["Değer (USD)"] = values_usd
    df["Değer (TL)"] = df["Değer (USD)"] * usdtry
    df["Kâr/Zarar (USD)"] = df["Değer (USD)"] - (df["Miktar"] * df["Alış"])
    df["Kâr/Zarar (TL)"] = df["Kâr/Zarar (USD)"] * usdtry

    st.dataframe(df, use_container_width=True)

    col1, col2 = st.columns(2)
    col1.metric("Toplam Portföy (USD)", f"${df['Değer (USD)'].sum():,.2f}")
    col2.metric("Toplam Portföy (TL)", f"{df['Değer (TL)'].sum():,.2f} ₺")

    st.subheader("📊 Dağılım")
    st.bar_chart(df.groupby("Tür")["Değer (TL)"].sum())

else:
    st.info("Henüz portföy boş.")
