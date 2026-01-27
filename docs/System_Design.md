# System Design

Dokumentasi desain sistem berdasarkan implementasi aktual.

## Architecture Overview
Bot berjalan sebagai aplikasi Python asynchronous
menggunakan python-telegram-bot v20+.

## Main Components
- Telegram Command & Callback Handler
- Yahoo Finance Data Fetcher
- Chart Generator (matplotlib)
- Monitoring Loop (asyncio)
- Technical Indicator Processor

## Data Flow
1. User mengirim command / button
2. Bot memproses input
3. Data saham diambil dari Yahoo Finance
4. Data dianalisis / divisualisasikan
5. Hasil dikirim kembali ke user

## Monitoring Mechanism
- Async loop berjalan di background
- Mengecek perubahan harga secara periodik
- Notifikasi dikirim jika melewati threshold

## Design Considerations
- Stabilitas lebih diutamakan dari kompleksitas
- Mudah dikembangkan ulang
- Fokus pada penggunaan personal
