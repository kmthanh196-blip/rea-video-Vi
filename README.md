# rea-video (bản fork tiếng Việt / English)

**Tiếng Việt** | [English](README.en.md) | [中文 (upstream)](i18n/README_zh.md)

Phân tích ngược bất kỳ video nào, theo từng shot: quay thật, AI tạo hay dựng bằng code — và làm lại như thế nào.

Đây là bản fork ưu tiên **tiếng Việt (mặc định) và tiếng Anh (dự phòng)** của [JuneYaooo/rea-video](https://github.com/JuneYaooo/rea-video), viết lại để một agent làm việc bằng tiếng Việt (Kiu) sử dụng hằng ngày. Tiếng Trung vẫn giữ để tương thích với upstream. Giấy phép Apache-2.0; xem `LICENSE` và `NOTICE` để biết ghi công gốc.

> ⚠️ rea-video là dự án mã nguồn mở. Tác giả gốc không phát hành token tiền mã hoá nào; token mang tên dự án là không liên quan, hãy cảnh giác lừa đảo.

## Nó làm gì

Đưa vào một video, nhận lại:

- **Báo cáo** (`report.html` / PDF) cho người đọc: kết luận cách sản xuất, nội dung và cấu trúc, nhân vật/bối cảnh, âm thanh, quay và dựng, đóng gói hậu kỳ, kế hoạch làm lại, danh sách shot, điểm chưa xác định.
- **Gói [VIDEO.md](https://videomd.github.io/videomd/)** cho agent: thông tin chia lớp để model chỉ đọc phần cần thiết, tốn ít token.
- Phân loại từng shot: quay thật, video AI, avatar, dựng 3D, hoạt hình 2D, stop motion, cảnh phim, code/mẫu, quay màn hình, ảnh tĩnh lia-thu phóng, khung đứng yên; kèm bằng chứng đo được (nhịp khung, nhiễu cảm biến, nhãn AIGC/C2PA, chuyển động toàn khung) và rà soát bằng mắt cho shot chưa chắc chắn.
- Phụ đề/chữ trang trí (xuất SRT/ASS), sticker/GIF/hình trong hình, tách giọng-nhạc-hiệu ứng, BPM, hiệu ứng khớp sự kiện hình nào.
- Kế hoạch làm lại theo model video bạn chọn: đơn vị tạo hình, prompt (tiếng Anh, kèm giải thích tiếng Việt), phương án quay cho shot thật, tư liệu cần chuẩn bị.

## Bắt đầu nhanh

Cần Python ≥ 3.10 và ffmpeg. Cài trong môi trường cách ly (venv hoặc pipx), không cài vào Python hệ thống:

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[ocr,dev]"
.venv/bin/rea-video --help          # trợ giúp tiếng Việt mặc định
.venv/bin/rea-video prefs lang vi   # báo cáo tiếng Việt (mặc định của bản fork)
```

Phân tích một video, chạy offline trước (không gửi dữ liệu ra ngoài):

```bash
.venv/bin/rea-video decompose video.mp4 -o out/video --lang vi
.venv/bin/rea-video summary out/video/breakdown.json
# mở out/video/report.html
```

Video tiếng Việt (phụ đề/thoại): thêm `--ocr-lang vi --asr-lang vi`. Model OCR/ASR tiếng Việt đã ghim sẵn (tải lần đầu khoảng 8 MB / 78 MB, kiểm SHA-256) — xem [docs/vi-ocr-asr.md](docs/vi-ocr-asr.md). Thêm `--offline` để không tải model và không gọi dịch vụ ngoài, chỉ dùng cache cục bộ.

Muốn model thị giác (Gemini/Doubao/endpoint tương thích) xét shot chưa chắc chắn thì cấu hình khoá rồi thêm `--vlm`. **Lưu ý riêng tư:** khi bật VLM, khung hình/clip được gửi tới dịch vụ đó. Mặc định không bật.

## Ngôn ngữ

| Bề mặt | Mặc định | Tuỳ chọn |
|---|---|---|
| Báo cáo, kết luận | Tiếng Việt | `--lang en` / `--lang zh`, `prefs lang` |
| Trợ giúp CLI, thông báo | Tiếng Việt | `--lang en` / `--lang zh`, `$REA_VIDEO_LANG` |
| Prompt tạo video/ảnh | Tiếng Anh | giải thích kèm tiếng Việt trong báo cáo |
| OCR phụ đề | theo video | `--ocr-lang vi\|zh\|en\|ja\|ko` |
| Nhận dạng giọng nói | `auto` | `--asr-lang vi\|bn\|es\|auto` |

Chuỗi chưa dịch sang tiếng Việt sẽ hiển thị tiếng Anh (không lẫn tiếng Trung). Mức độ bao phủ dịch đo bằng `python3 scripts/i18n_coverage.py`; chi tiết ở [docs/vi-en-status.md](docs/vi-en-status.md).

## Tài liệu

- [Quy trình vận hành tiếng Việt](docs/workflow-vi.md) — từ cài đặt tới kế hoạch làm lại
- [Trạng thái Việt/Anh](docs/vi-en-status.md) — đã làm gì, giới hạn còn lại
- [OCR/ASR tiếng Việt](docs/vi-ocr-asr.md) — model đã chọn, kiểm chứng, chế độ offline
- [Audit bảo mật](docs/security-audit-vi.md) — kết quả kiểm tra tĩnh và biện pháp đã sửa
- English docs: [workflow](docs/en/workflow.md), [CLI](docs/en/cli.md), [what it detects](docs/en/what-it-detects.md)

## Bảo mật và riêng tư

- Mặc định chạy tại máy; chỉ tải model đã ghim SHA-256 khi tính năng tương ứng chạy lần đầu. `--offline` chặn mọi tải model và gọi dịch vụ ngoài.
- File `.env` chỉ nạp các biến thuộc rea-video (allowlist); endpoint VLM/Gemini bắt buộc HTTPS (trừ localhost).
- Không telemetry. Không quảng bá nhà tài trợ trong luồng chính.
- Chi tiết và phần chưa sửa: [docs/security-audit-vi.md](docs/security-audit-vi.md).

## Ghi công

Dựa trên [rea-video](https://github.com/JuneYaooo/rea-video) của JuneYaooo (Apache-2.0), lấy cảm hứng từ REA (Reverse Engineer Anything). Tách âm thanh dùng UVR MDX-Net và BandIt v2 (trọng số CC BY-SA 4.0), tải khi dùng lần đầu, không nằm trong repo.

Chỉ dùng để học cấu trúc, nhịp và kỹ thuật rồi làm lại bằng tư liệu bạn có quyền sử dụng. Không đăng lại video, nhạc, nhân vật hay hình ảnh của người khác.
