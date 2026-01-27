# Feature Evolution

Dokumentasi ini menjelaskan bagaimana fitur bot berkembang
berdasarkan implementasi langsung di dalam kode.

---

## Core Interaction (Telegram Menu & Command)

### Implementation
- Menggunakan InlineKeyboardButton
- Mapping button → command manual (/harga, /grafik, dll)

### Purpose
Mempermudah navigasi bagi pengguna tanpa harus menghafal command.

---

## Price Check Feature (`/harga`)

### Initial Implementation
- Mengambil data harga saham dari Yahoo Finance (`yfinance`)
- Menampilkan harga terakhir berdasarkan data historis terbaru

### Improvement
- Deteksi kondisi market buka / tutup
- Penyesuaian pesan berdasarkan tanggal terakhir data tersedia

---

## Chart Feature (`/grafik`)

### Motivation
Visualisasi dibutuhkan untuk memahami pergerakan harga.

### Implementation
- Mengambil data 1 bulan terakhir
- Menggunakan matplotlib
- Grafik dikirim sebagai gambar ke Telegram

---

## Monitoring Feature (`/monitor`)

### Problem
Monitoring manual membutuhkan pengecekan berulang.

### Implementation
- Monitoring berbasis polling (async loop)
- Threshold perubahan harga (%)
- Interval dapat diatur oleh user

### Current Limitation
- Belum berbasis event-driven
- Fokus pada monitoring personal (single user context)

---

## Technical Report Feature (`/laporan`)

### Indicators Implemented
- Moving Average (MA20 & MA50)
- RSI (14)
- MACD

### Approach
- Analisis numerik sederhana
- Output diformat agar mudah dipahami
- Ditambahkan penjelasan awam berbasis kondisi teknikal

---

## Experimental / Placeholder Features

### Analisa Saham
- Saat ini masih placeholder
- Disiapkan untuk pengembangan lanjutan

### Info Dividen
- Informasi bersifat global
- Belum spesifik IDX
