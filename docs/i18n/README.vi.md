[한국어](../../README.md) · [English](../../README.md#english) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt-BR.md) · [Русский](README.ru.md) · [العربية](README.ar.md) · [עברית](README.he.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md)

---

<p align="center"><img src="../icon.svg" width="96" alt="Joy Bridge"></p>

# Joy Bridge

*Thông báo của bạn, đến nơi bạn muốn.*

Ứng dụng **miễn phí, mã nguồn mở** chuyển thông báo KakaoTalk, SMS và ứng dụng nhắn tin sang Telegram, webhook hoặc máy chủ của bạn. Không quảng cáo, không giới hạn thời gian.

**[⬇ Tải ứng dụng Android (APK)](https://github.com/kakaka79da/joy-bridge/releases/latest)**

## Android — 5 phút

1. Cài APK (cho phép “ứng dụng không rõ nguồn gốc”)
2. Trong Telegram, @BotFather → /newbot rồi sao chép token
3. Ở “01 · Nơi nhận” dán token → nhắn cho bot → “Tìm chat ID”
4. Ở “02” chọn ứng dụng; ở “03” cho phép truy cập thông báo và loại khỏi tối ưu hóa pin
5. Ở “04” gửi thử → đến Telegram là xong

> Nếu bị chặn là “cài đặt bị hạn chế”: Cài đặt → Ứng dụng → Joy Bridge → ⋮ → Cho phép cài đặt bị hạn chế. Hướng dẫn trong ứng dụng sẽ dẫn bạn từng bước.

## iPhone

iOS không cho đọc thông báo của ứng dụng khác nên **không thể chuyển KakaoTalk**. Có thể dùng tự động hóa của ứng dụng **Phím tắt** để gửi Tin nhắn (SMS/iMessage) và email sang Telegram.

1. Phím tắt → Tự động hóa → + → “Tin nhắn” (hoặc Email) → Chạy ngay lập tức
2. Tác vụ “Nhận nội dung của URL”: `https://api.telegram.org/bot<TOKEN>/sendMessage`, phương thức POST, JSON `chat_id` và `text` (Đầu vào phím tắt › Người gửi, Nội dung)
3. ⚠ Phím tắt chứa token — đừng chia sẻ

→ [Shortcuts guide (English)](../../apple/README.en.md)

## Máy chủ trợ lý AI (tùy chọn)

Chạy trên Raspberry Pi, Linux, macOS hoặc Docker: AI phân loại email và thông báo, trích lịch hẹn và soạn nháp trả lời. Hỗ trợ Hermes, OpenClaw và MCP. Không bao giờ gửi email nếu không có mã chỉ bạn nhận được.

→ [Server guide (English)](../SERVER.en.md)

---

Quyền riêng tư: không gửi gì cho nhà phát triển. Thông báo chỉ đến nơi bạn chọn. · [Privacy](../../PRIVACY.md)

mkang · MIT License · kakakaminho@gmail.com

Nếu thấy hữu ích, hãy mời tôi một ly cà phê. [KakaoPay](https://qr.kakaopay.com/Ej8qYaJqu) · [Ko-fi](https://ko-fi.com/aurum428) · [PayPal.Me](https://paypal.me/aurum428)

<sub>Ủng hộ là tự nguyện, không phải mua hàng hay đăng ký.</sub>

Tài liệu đầy đủ: [English](../../README.md#english) · [한국어](../../README.md)
