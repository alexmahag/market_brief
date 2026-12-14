import os
import time
import urllib.parse
import requests
import yfinance as yf
import feedparser
from datetime import datetime
import pytz

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

# Nifty 50 Constituents ordered by NSE Free-Float Weightage (%)
NIFTY50_BY_WEIGHT = [
    ("HDFCBANK.NS", "HDFC Bank", 11.09),
    ("ICICIBANK.NS", "ICICI Bank", 9.99),
    ("RELIANCE.NS", "Reliance Industries", 7.65),
    ("BHARTIARTL.NS", "Bharti Airtel", 5.40),
    ("LT.NS", "Larsen & Toubro", 4.07),
    ("SBIN.NS", "SBI", 3.98),
    ("INFY.NS", "Infosys", 3.46),
    ("AXISBANK.NS", "Axis Bank", 3.31),
    ("KOTAKBANK.NS", "Kotak Mahindra Bank", 3.12),
    ("M&M.NS", "Mahindra & Mahindra", 2.59),
    ("BAJFINANCE.NS", "Bajaj Finance", 2.44),
    ("ITC.NS", "ITC", 2.35),
    ("TCS.NS", "TCS", 2.28),
    ("HINDUNILVR.NS", "Hindustan Unilever", 2.15),
    ("SUNPHARMA.NS", "Sun Pharma", 1.98),
    ("NTPC.NS", "NTPC", 1.72),
    ("MARUTI.NS", "Maruti Suzuki", 1.65),
    ("TITAN.NS", "Titan", 1.58),
    ("ULTRACEMCO.NS", "UltraTech Cement", 1.49),
    ("TATASTEEL.NS", "Tata Steel", 1.42),
    ("POWERGRID.NS", "Power Grid", 1.38),
    ("HCLTECH.NS", "HCL Tech", 1.35),
    ("TMPV.NS", "Tata Motors PV", 1.30),
    ("TRENT.NS", "Trent", 1.26),
    ("BEL.NS", "Bharat Electronics", 1.24),
    ("BAJAJFINSV.NS", "Bajaj Finserv", 1.18),
    ("ONGC.NS", "ONGC", 1.12),
    ("JSWSTEEL.NS", "JSW Steel", 1.08),
    ("ADANIPORTS.NS", "Adani Ports", 1.05),
    ("ASIANPAINT.NS", "Asian Paints", 1.02),
    ("HINDALCO.NS", "Hindalco", 0.98),
    ("COALINDIA.NS", "Coal India", 0.96),
    ("GRASIM.NS", "Grasim", 0.94),
    ("TECHM.NS", "Tech Mahindra", 0.91),
    ("BAJAJ-AUTO.NS", "Bajaj Auto", 0.89),
    ("NESTLEIND.NS", "Nestle India", 0.85),
    ("WIPRO.NS", "Wipro", 0.82),
    ("CIPLA.NS", "Cipla", 0.79),
    ("SBILIFE.NS", "SBI Life", 0.76),
    ("DRREDDY.NS", "Dr Reddy's", 0.74),
    ("EICHERMOT.NS", "Eicher Motors", 0.72),
    ("APOLLOHOSP.NS", "Apollo Hospitals", 0.70),
    ("HDFCLIFE.NS", "HDFC Life", 0.68),
    ("INDIGO.NS", "InterGlobe Aviation", 0.66),
    ("SHRIRAMFIN.NS", "Shriram Finance", 0.64),
    ("ADANIENT.NS", "Adani Enterprises", 0.62),
    ("TATACONSUM.NS", "Tata Consumer", 0.58),
    ("BPCL.NS", "BPCL", 0.55),
    ("HEROMOTOCO.NS", "Hero MotoCorp", 0.52),
    ("INDUSINDBK.NS", "IndusInd Bank", 0.48),
]


def get_quote(ticker, label):
    try:
        data = yf.Ticker(ticker).history(period="2d")
        if len(data) >= 2:
            prev_close = data["Close"].iloc[-2]
            last_close = data["Close"].iloc[-1]
            chg = last_close - prev_close
            pct = (chg / prev_close) * 100
            icon = "🟢" if chg >= 0 else "🔴"
            return f"{icon} *{label}:* {last_close:,.2f} ({chg:+.2f} / {pct:+.2f}%)"
    except Exception:
        pass
    return f"⚪ *{label}:* Data unavailable"


def get_rss_headlines(rss_url, limit=2):
    try:
        feed = feedparser.parse(rss_url)
        items = []
        for entry in feed.entries[:limit]:
            title = entry.title.split(" - ")[0].replace("*", "").replace("_", "").strip()
            items.append(f"• {title}")
        return items
    except Exception:
        return []


def get_stock_news_by_weight():
    lines = []
    for idx, (ticker, name, weight) in enumerate(NIFTY50_BY_WEIGHT, start=1):
        query = urllib.parse.quote(f'"{name}" stock OR share NSE when:1d')
        rss_url = f"https://google.com{query}&hl=en-IN&gl=IN&ceid=IN:en"
        headlines = get_rss_headlines(rss_url, limit=1)
        if headlines:
            clean_headline = headlines[0].lstrip("• ").strip()
            lines.append(f"*{idx}. {name} ({weight:.2f}%):* {clean_headline}")
        else:
            lines.append(f"*{idx}. {name} ({weight:.2f}%):* No major 24h headline")
        time.sleep(0.15)  # Gentle pause to avoid RSS rate limiting
    return lines


def send_telegram(text):
    url = f"https://telegram.org{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True,
    }
    resp = requests.post(url, json=payload, timeout=15)
    resp.raise_for_status()


def main():
    ist = pytz.timezone("Asia/Kolkata")
    now_str = datetime.now(ist).strftime("%a, %d %b %Y • %I:%M %p IST")

    # 1. Indices & Key Stocks
    india_section = "\n".join([
        get_quote("^NSEI", "Nifty 50"),
        get_quote("^NSEBANK", "Bank Nifty"),
        get_quote("SBIN.NS", "SBIN"),
    ])

    # 2. International Markets
    global_section = "\n".join([
        get_quote("^GSPC", "S&P 500 (US)"),
        get_quote("^IXIC", "Nasdaq (US)"),
        get_quote("^N225", "Nikkei 225 (Japan)"),
        get_quote("^HSI", "Hang Seng (HK)"),
    ])

    # 3. GIFT Nifty Cues
    gift_query = urllib.parse.quote('"GIFT Nifty" when:1d')
    gift_items = get_rss_headlines(
        f"https://google.com{gift_query}&hl=en-IN&gl=IN&ceid=IN:en",
        limit=2,
    )
    gift_section = "\n".join(gift_items) if gift_items else "• No fresh GIFT Nifty headline found."

    # 4. Nifty 50 Stock News Ranked by Weightage
    weighted_news = get_stock_news_by_weight()

    # Split into Telegram-safe message chunks (< 3800 chars each)
    msg_part_1 = (
        f"📊 *MORNING MARKET BRIEFING (PART 1/2)*\n"
        f"_{now_str}_\n\n"
        f"🇮🇳 *NIFTY 50 & KEY LEVELS (PREV CLOSE)*\n{india_section}\n\n"
        f"🌏 *GLOBAL MARKET CUES*\n{global_section}\n\n"
        f"🚀 *GIFT NIFTY CUES*\n{gift_section}\n\n"
        f"⚖️ *NIFTY 50 NEWS BY WEIGHTAGE (#1–#15)*\n"
        + "\n".join(weighted_news[:15])
    )
    send_telegram(msg_part_1)
    time.sleep(1)

    # Send remaining stocks (#16–#50) split safely into chunks of 18 stocks each
    msg_part_2 = (
        f"⚖️ *NIFTY 50 NEWS BY WEIGHTAGE (#16–#33)*\n\n"
        + "\n".join(weighted_news[15:33])
    )
    send_telegram(msg_part_2)
    time.sleep(1)

    msg_part_3 = (
        f"⚖️ *NIFTY 50 NEWS BY WEIGHTAGE (#34–#50)*\n\n"
        + "\n".join(weighted_news[33:])
    )
    send_telegram(msg_part_3)


if __name__ == "__main__":
    main()
