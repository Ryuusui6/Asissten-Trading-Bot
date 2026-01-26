# 📈 Telegram Bot Saham IDX (Stable Version)

Telegram Bot untuk memantau saham Indonesia (IDX) secara real-time menggunakan Yahoo Finance.  
Bot ini dirancang sebagai **asisten trading pribadi** dengan fitur cek harga, grafik, monitoring otomatis, dan laporan teknikal sederhana.

> Dibuat untuk keperluan personal, edukasi, dan riset.  
> **Bukan rekomendasi investasi.**

---

## 🚀 Fitur Utama

- 📈 **Cek Harga Saham**
  - Harga terakhir saham IDX
  - Deteksi kondisi market buka / tutup

- 📉 **Grafik Harga**
  - Grafik pergerakan harga 1 bulan
  - Otomatis dikirim sebagai gambar

- ⏰ **Monitoring Harga Otomatis**
  - Pantau saham pilihan
  - Notifikasi Telegram jika harga berubah signifikan
  - Interval monitoring bisa diatur

- 📊 **Laporan Teknikal Lengkap**
  - Moving Average (MA20 & MA50)
  - RSI (Relative Strength Index)
  - MACD
  - Penjelasan sederhana untuk pemula

- 📌 **Tips Saham**
  - Edukasi dasar manajemen risiko

---

## 🧠 Indikator Teknikal yang Digunakan

- **Moving Average (MA)**
  - MA20
  - MA50

- **RSI (14)**
  - Oversold (<30)
  - Netral
  - Overbought (>70)

- **MACD**
  - Momentum positif / melemah

---

## 🧾 Perintah Bot

| Perintah | Fungsi |
|--------|-------|
| `/start` | Menampilkan menu utama |
| `/harga <kode>` | Cek harga saham |
| `/grafik <kode>` | Grafik harga 1 bulan |
| `/monitor <kode>` | Aktifkan monitoring |
| `/stopmonitor <kode>` | Hentikan monitoring |
| `/atur_interval <menit>` | Atur interval monitoring |
| `/laporan <kode>` | Laporan teknikal lengkap |

Contoh:
/harga BBCA
/grafik BBCA
/monitor BBCA

