import os
import requests
import yfinance as yf
import feedparser
from datetime import datetime
import pytz

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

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

def get_news(rss_url, limit=4):
    feed = feedparser.parse(rss_url)
    items = []
    for entry in feed.entries[:limit]:
        title = entry.title.replace("*", "").replace("_", "")
        items.append(f"• {title}")
    return "\n".join(items) if items else "• No major headlines found."

def build_message():
    ist = pytz.timezone("Asia/Kolkata")
    now_str = datetime.now(ist).strftime("%a, %d %b %Y • %I:%M %p IST")

    # 1. Indian & Key Stocks
    india_section = "\n".join([
        get_quote("^NSEI", "Nifty 50"),
        get_quote("^NSEBANK", "Bank Nifty"),
        get_quote("SBIN.NS", "SBIN")
    ])

    # 2. International Markets
    global_section = "\n".join([
        get_quote("^GSPC", "S&P 500 (US)"),
        get_quote("^IXIC", "Nasdaq (US)"),
        get_quote("^N225", "Nikkei 225 (Japan)"),
        get_quote("^HSI", "Hang Seng (HK)")
    ])

    # 3. GIFT Nifty & Indian Market News
    gift_news = get_news(
        "https://google.com",
        limit=2
    )
    stock_news = get_news(
        "https://indiatimes.com",
        limit=4
    )

    msg = (
        f"📊 *MORNING MARKET BRIEFING*\n"
        f"_{now_str}_\n\n"
        f"🇮🇳 *NIFTY 50 & KEY STOCKS (PREV CLOSE)*\n{india_section}\n\n"
        f"🌏 *GLOBAL MARKET CUES*\n{global_section}\n\n"
        f"🚀 *GIFT NIFTY CUES*\n{gift_news}\n\n"
        f"📰 *TOP INDIAN STOCK NEWS*\n{stock_news}"
    )
    return msg

def send_telegram(text):
    url = f"https://telegram.org{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True
    }
    resp = requests.post(url, json=payload, timeout=15)
    resp.raise_for_status()

if __name__ == "__main__":
    briefing = build_message()
    send_telegram(briefing)
