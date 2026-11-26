[한국어](../../README.md) · [English](../../README.md#english) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt-BR.md) · [Русский](README.ru.md) · [العربية](README.ar.md) · [עברית](README.he.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md)

---

<p align="center"><img src="../icon.svg" width="96" alt="Joy Bridge"></p>

# Joy Bridge

*Notifikasi Anda, ke mana pun Anda mau.*

Aplikasi **gratis dan sumber terbuka** yang meneruskan notifikasi KakaoTalk, SMS, dan aplikasi pesan ke Telegram, webhook, atau server Anda sendiri. Tanpa iklan, tanpa batas waktu.

**[⬇ Unduh aplikasi Android (APK)](https://github.com/kakaka79da/joy-bridge/releases/latest)**

## Android — 5 menit

1. Pasang APK (izinkan “aplikasi tak dikenal”)
2. Di Telegram, @BotFather → /newbot lalu salin token
3. Di “01 · Tujuan” tempel token → kirim pesan ke bot → “Cari chat ID”
4. Di “02” pilih aplikasi; di “03” izinkan akses notifikasi dan kecualikan dari pengoptimalan baterai
5. Di “04” kirim uji → sampai di Telegram berarti selesai

> Jika diblokir sebagai “setelan terbatas”: Setelan → Aplikasi → Joy Bridge → ⋮ → Izinkan setelan terbatas. Tutorial di aplikasi memandu langkah demi langkah.

## iPhone

iOS tidak mengizinkan membaca notifikasi aplikasi lain, jadi **KakaoTalk tidak bisa**. Otomatisasi di aplikasi **Pintasan** dapat mengirim Pesan (SMS/iMessage) dan email ke Telegram.

1. Pintasan → Otomatisasi → + → “Pesan” (atau Email) → Jalankan Segera
2. Tindakan “Dapatkan Konten URL”: `https://api.telegram.org/bot<TOKEN>/sendMessage`, metode POST, JSON `chat_id` dan `text` (Input Pintasan › Pengirim, Konten)
3. ⚠ Pintasan berisi token Anda — jangan dibagikan

→ [Shortcuts guide (English)](../../apple/README.en.md)

## Server asisten AI (opsional)

Berjalan di Raspberry Pi, Linux, macOS, atau Docker: AI memilah email dan notifikasi, mengambil jadwal, dan membuat draf balasan. Mendukung Hermes, OpenClaw, dan MCP. Email tidak pernah terkirim tanpa kode yang hanya Anda terima.

→ [Server guide (English)](../SERVER.en.md)

---

Privasi: tidak ada yang dikirim ke pengembang. Notifikasi hanya ke tempat yang Anda pilih. · [Privacy](../../PRIVACY.md)

mkang · MIT License · kakakaminho@gmail.com

Jika ini membantu, traktir saya kopi. [KakaoPay](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>Dukungan bersifat sukarela, bukan pembelian atau langganan.</sub>

Dokumentasi lengkap: [English](../../README.md#english) · [한국어](../../README.md)
