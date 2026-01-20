# ============================================================
# TELEGRAM BOT SAHAM IDX – STABLE VERSION
# Author: Ryuu
# Assistant: Nia 🤍
# ============================================================

# ====== DEPENDENSI (JALANKAN SEKALI JIKA BELUM) ======
# !pip install python-telegram-bot yfinance matplotlib nest_asyncio

# ====== IMPORT ======
import nest_asyncio
nest_asyncio.apply()

import pandas as pd
import numpy as np
import yfinance as yf
import matplotlib.pyplot as plt
import datetime
import asyncio
import requests

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

# ====== TOKEN TELEGRAM BOT RYU ======
BOT_TOKEN = 'TOKEN TELEGRAM BOT'

# ====== INISIALISASI BOT ======
app = Application.builder().token(BOT_TOKEN).build()

# ====== KONFIGURASI MONITOR ======
monitoring = {}
threshold_percentage = 2      # perubahan harga (%)
interval_seconds = 300        # default 5 menit


# ============================================================
# ======================= MENU START =========================
# ============================================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📈 Cek Harga", callback_data="harga")],
        [InlineKeyboardButton("📉 Grafik Saham", callback_data="grafik")],
        [InlineKeyboardButton("📊 Laporan Lengkap", callback_data="laporan")],
        [InlineKeyboardButton("⏰ Monitor Saham", callback_data="monitor")],
        [InlineKeyboardButton("❌ Stop Monitor", callback_data="stopmonitor")],
        [InlineKeyboardButton("🔧 Atur Interval", callback_data="atur_interval")],
        [InlineKeyboardButton("📌 Tips Saham", callback_data="catatan")],
        [InlineKeyboardButton("📊 Rekomendasi Saham", callback_data="analisa")],
        [InlineKeyboardButton("📅 Info Dividen", callback_data="dividen")]
    ]

    await update.message.reply_text(
        "Halo 👋\nPilih menu di bawah:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# ============================================================
# ==================== HANDLER BUTTON ========================
# ============================================================
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    mapping = {
        "harga": "Ketik /harga <kode_saham>",
        "grafik": "Ketik /grafik <kode_saham>",
        "monitor": "Ketik /monitor <kode_saham>",
        "stopmonitor": "Ketik /stopmonitor <kode_saham>",
        "atur_interval": "Ketik /atur_interval <menit>"
    }

    if query.data in mapping:
        await query.edit_message_text(mapping[query.data])
    elif query.data == "catatan":
        await catatan(query, context)
    elif query.data == "analisa":
        await analisa(query, context)
    elif query.data == "dividen":
        await dividen(query, context)


# ============================================================
# ======================= CEK HARGA ==========================
# ============================================================
async def harga(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Format: /harga <kode_saham>")
        return

    kode = context.args[0].upper()
    saham = yf.Ticker(kode + ".JK")

    try:
        data = saham.history(period="5d").dropna()
        if data.empty:
            await update.message.reply_text(f"❌ Data {kode} tidak tersedia.")
            return

        last_price = data["Close"].iloc[-1]
        last_date = data.index[-1].date()
        today = datetime.datetime.now().date()

        if last_date == today:
            msg = f"📈 {kode}\nHarga terkini: Rp {last_price:,.2f}"
        else:
            msg = (
                f"📊 {kode} (Market Tutup)\n"
                f"Penutupan {last_date.strftime('%d %b %Y')}:\n"
                f"Rp {last_price:,.2f}"
            )

        await update.message.reply_text(msg)

    except Exception as e:
        print("ERROR harga():", e)
        await update.message.reply_text("⚠️ Gagal mengambil data harga.")


# ============================================================
# ======================== GRAFIK ============================
# ============================================================
async def grafik(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Format: /grafik <kode_saham>")
        return

    kode = context.args[0].upper()
    saham = yf.Ticker(kode + ".JK")

    try:
        data = saham.history(period="1mo")
        if data.empty:
            await update.message.reply_text("Data tidak tersedia.")
            return

        plt.figure(figsize=(10, 4))
        plt.plot(data.index, data["Close"])
        plt.title(f"Grafik Harga {kode} (1 Bulan)")
        plt.grid(True)
        plt.tight_layout()
        plt.savefig("grafik.png")
        plt.close()

        await update.message.reply_photo(open("grafik.png", "rb"))

    except Exception as e:
        print("ERROR grafik():", e)
        await update.message.reply_text("⚠️ Gagal membuat grafik.")


# ============================================================
# ======================== MONITOR ===========================
# ============================================================
async def monitor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Format: /monitor <kode_saham>")
        return

    kode = context.args[0].upper()
    monitoring[kode] = {
        "user": update.effective_chat.id,
        "last_price": None
    }

    await update.message.reply_text(
        f"✅ {kode} dimonitor.\nNotifikasi akan dikirim jika harga berubah signifikan."
    )


async def stopmonitor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Format: /stopmonitor <kode_saham>")
        return

    kode = context.args[0].upper()
    if kode in monitoring:
        del monitoring[kode]
        await update.message.reply_text(f"❌ Monitoring {kode} dihentikan.")
    else:
        await update.message.reply_text("Saham tidak sedang dimonitor.")


async def atur_interval(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global interval_seconds
    try:
        menit = int(context.args[0])
        interval_seconds = menit * 60
        await update.message.reply_text(f"⏱ Interval diatur ke {menit} menit.")
    except:
        await update.message.reply_text("Format: /atur_interval <menit>")


# ============================================================
# =================== LOOP MONITOR BACKGROUND =================
# ============================================================
async def monitor_loop():
    while True:
        for kode, info in list(monitoring.items()):
            try:
                saham = yf.Ticker(kode + ".JK")
                harga = saham.history(period="1d")["Close"].iloc[-1]

                last = info["last_price"]
                if last and abs((harga - last) / last) * 100 >= threshold_percentage:
                    await app.bot.send_message(
                        info["user"],
                        f"🚨 {kode} berubah signifikan\nHarga: Rp {harga:,.2f}"
                    )

                monitoring[kode]["last_price"] = harga

            except Exception as e:
                print(f"Monitor error {kode}:", e)

        await asyncio.sleep(interval_seconds)


# ============================================================
# ===================== INDIKATOR TEKNIKAL ====================
# ============================================================
def hitung_rsi(series, period=14):
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    rs = gain.rolling(period).mean() / loss.rolling(period).mean()
    return 100 - (100 / (1 + rs))


def hitung_macd(series):
    ema12 = series.ewm(span=12, adjust=False).mean()
    ema26 = series.ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    signal = macd.ewm(span=9, adjust=False).mean()
    return macd, signal


# ============================================================
# =================== PENJELASAN AWAM ========================
# ============================================================
def penjelasan_awam(tren, momentum, kondisi_rsi, data_len):
    if data_len < 50:
        return (
            "Saham ini masih tergolong baru sehingga data historisnya belum cukup "
            "untuk dianalisis secara teknikal dengan akurat."
        )

    if "Turun" in tren:
        return "Harga saham cenderung melemah dan masih berisiko bagi pemula."

    if "Naik" in tren:
        return "Harga saham mulai menunjukkan kenaikan, namun tetap perlu kehati-hatian."

    return "Pergerakan harga masih belum memiliki arah yang jelas."


# ============================================================
# ===================== LAPORAN LENGKAP ======================
# ============================================================
async def laporan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Format: /laporan <kode_saham>")
        return

    kode = context.args[0].upper()
    saham = yf.Ticker(kode + ".JK")

    try:
        data = saham.history(period="3mo").dropna()
        if data.empty:
            await update.message.reply_text("Data tidak tersedia.")
            return

        close = data["Close"]
        last_price = close.iloc[-1]
        last_date = close.index[-1].date()

        ma20 = close.rolling(20).mean().iloc[-1]
        ma50 = close.rolling(50).mean().iloc[-1]

        rsi = hitung_rsi(close).iloc[-1]
        macd, signal = hitung_macd(close)

        tren = "Naik 📈" if ma20 > ma50 else "Turun 📉"
        momentum = "Positif" if macd.iloc[-1] > signal.iloc[-1] else "Melemah"

        kondisi_rsi = (
            "Oversold" if rsi < 30 else
            "Overbought" if rsi > 70 else
            "Netral"
        )

        penjelasan = penjelasan_awam(tren, momentum, kondisi_rsi, len(data))

        pesan = (
            f"📊 LAPORAN LENGKAP – {kode}\n\n"
            f"Harga Terakhir:\nRp {last_price:,.2f} ({last_date})\n\n"
            f"📈 Tren:\nMA20: {ma20:,.2f}\nMA50: {ma50:,.2f}\nArah: {tren}\n\n"
            f"📊 Indikator:\nRSI: {rsi:.2f} ({kondisi_rsi})\nMACD: {momentum}\n\n"
            f"💬 Penjelasan Sederhana:\n{penjelasan}\n\n"
            f"⚠️ Disclaimer:\nBukan rekomendasi beli/jual."
        )

        await update.message.reply_text(pesan)

    except Exception as e:
        print("ERROR laporan():", e)
        await update.message.reply_text("⚠️ Gagal membuat laporan.")


# ============================================================
# ====================== INFO LAIN ===========================
# ============================================================
async def catatan(update, context):
    await update.edit_message_text(
        "📌 Tips:\n"
        "- Jangan FOMO\n"
        "- Gunakan cut loss\n"
        "- Pahami risiko"
    )


async def analisa(update, context):
    await update.edit_message_text(
        "📊 Fitur ini masih tahap pengembangan."
    )


async def dividen(update, context):
    await update.edit_message_text(
        "📅 Informasi dividen bersifat global dan tidak spesifik IDX."
    )


# ============================================================
# ===================== JALANKAN BOT =========================
# ============================================================
loop = asyncio.get_event_loop()
loop.create_task(monitor_loop())

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("harga", harga))
app.add_handler(CommandHandler("grafik", grafik))
app.add_handler(CommandHandler("monitor", monitor))
app.add_handler(CommandHandler("stopmonitor", stopmonitor))
app.add_handler(CommandHandler("atur_interval", atur_interval))
app.add_handler(CommandHandler("laporan", laporan))
app.add_handler(CallbackQueryHandler(button))

app.run_polling()
#imam make yg ini 18 januari 2026