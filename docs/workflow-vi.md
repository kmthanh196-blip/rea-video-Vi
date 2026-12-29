# Quy trình vận hành (tiếng Việt)

Bản fork này ưu tiên tiếng Việt, dự phòng tiếng Anh, giữ tiếng Trung tương thích cũ. Quy trình dưới đây là cách Kiu (agent) dùng công cụ hằng ngày: **offline trước, chỉ gửi dữ liệu ra ngoài khi được phép**.

## 1. Cài đặt cách ly

Cần Python ≥ 3.10 và ffmpeg.

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[ocr,dev]"     # OCR + công cụ phát triển/test
.venv/bin/pip install -e ".[asr]"         # tuỳ chọn: nhận dạng giọng nói cục bộ
.venv/bin/rea-video --help                # trợ giúp tiếng Việt
.venv/bin/rea-video prefs lang vi
```

Không chạy script cài đặt gốc liên kết skill vào thư mục agent toàn cục nếu chưa được người dùng đồng ý. Không cài vào Python hệ thống.

Lần chạy đầu, một số tính năng tải model đã ghim SHA-256 về `~/.cache/rea-video/models` (tách giọng/nhạc ~67 MB, hiệu ứng ~149 MB, ASR ~160 MB, ASR tiếng Việt ~78 MB, OCR tiếng Việt ~8 MB, tách người nói ~35 MB, khuôn mặt ~3,8 MB). Muốn hoàn toàn không tải và không gọi dịch vụ ngoài: thêm `--offline` (hoặc `prefs offline on` / `REA_VIDEO_OFFLINE=1`) — chỉ dùng model đã có trong cache và khớp SHA-256; lớp nào thiếu model sẽ bị bỏ qua thay vì âm thầm lên mạng.

## 2. Phân tích offline

```bash
.venv/bin/rea-video decompose video.mp4 -o out/video --lang vi --offline   # bỏ --offline nếu cho phép tải model lần đầu
.venv/bin/rea-video summary out/video/breakdown.json
```

- `--lang vi|en|zh` (chấp nhận cả `vi-VN`, `en-US`, `zh-CN`) đặt ngôn ngữ báo cáo/kết luận/mô tả. Không truyền thì lấy `prefs lang`, mặc định `vi`.
- Video phụ đề/thoại tiếng Việt: `--ocr-lang vi --asr-lang vi` (model tiếng Việt ghim sẵn, tải lần đầu, xem `vi-ocr-asr.md`). Video tiếng Anh: `--ocr-lang en`. Mặc định OCR là `zh` (Trung-Anh) theo upstream — hãy chọn đúng ngôn ngữ nội dung.
- Kết quả: `report.html` (người đọc), `breakdown.json` (dữ liệu), `VIDEO.md` + `video/` (agent đọc theo lớp), `storyboard.jpg`, khung đầu/cuối từng shot, `packaging/` (SRT/ASS, dòng thời gian, ảnh sticker), track âm thanh đã tách, clip hiệu ứng.

## 3. Rà soát bằng mắt (agent)

Công cụ đo pixel; một số nhãn cần nhìn khung hình. Agent xem được ảnh/video tự rà soát, không cần VLM ngoài:

```bash
.venv/bin/rea-video sight --by <tên/model>     # một lần cho mỗi agent/model
.venv/bin/rea-video review out/video --by <tên/model>
# điền out/video/review_answers.json theo review_tasks.json
.venv/bin/rea-video apply-review out/video --by <tên/model> --lang vi
.venv/bin/rea-video summary out/video/breakdown.json
```

- Bằng chứng, mô tả viết tiếng Việt; prompt tạo hình viết tiếng Anh.
- Shot không xem thì để `label_probs` là `{}`; đáp án được hợp nhất với số đo, bằng chứng cứng (nhịp khung, nhãn AIGC) vẫn có trọng lượng.
- Ưu tiên shot bị đánh dấu tranh cãi/chưa xác định. Không xem được hình thì không ghi đè nhãn của công cụ; liệt kê shot chưa chắc chắn.

Sửa một shot và để công cụ ghi nhớ:

```bash
.venv/bin/rea-video correct out/video --shots 3 --label still_motion --note "Ảnh tĩnh thu phóng chậm"
```

## 4. VLM ngoài (chỉ khi được phép)

Khi không có agent xem hình, hoặc cần nghe ngữ điệu/thoại, có thể cấu hình Gemini (`GEMINI_API_KEY`) hoặc endpoint tương thích OpenAI (`REA_VLM_BASE_URL`/`REA_VLM_API_KEY`/`REA_VLM_MODEL`, bắt buộc HTTPS trừ localhost) rồi thêm `--vlm`.

**Trước khi chạy:** nói rõ với người dùng khung hình/clip sẽ gửi tới dịch vụ nào. Kiểm tra dòng `VLM:` trong `summary`: `ok` là đã chạy, `partial` là một phần, `failed`/`not_configured` coi như không có VLM.

## 5. Kế hoạch làm lại

Khai ý định trong `out/video/remake/intent.yaml`:

```yaml
model: seedance-2.5
generate: ai           # ai: chỉ tạo shot AI; all: tạo mọi shot
swaps:
  - from: thỏi son gốc
    to: bình giữ nhiệt của tôi
    image: /đường/dẫn/tuyệt/đối/product.jpg
```

```bash
.venv/bin/rea-video models
.venv/bin/rea-video plan out/video
```

Prompt nháp nằm trong báo cáo (tiếng Anh). Prompt cuối ghi vào `out/video/remake/prompts.json` dạng `{"G1": "..."}` rồi chạy `plan` lại tới khi kiểm tra đạt. Tạo hình thật qua capsule-cinema có tính phí: chạy `--dry-run` trước và chờ người dùng xác nhận chi phí.

Shot dựng bằng code: `rea-video code-remake out/video` xuất dự án Python sửa được. Shot nhảy/hành động: `rea-video drive out/video` xuất video điều khiển chuyển động.

## 6. Tuỳ chọn thường dùng

```bash
.venv/bin/rea-video prefs                 # xem mọi tuỳ chọn (tiếng Việt)
.venv/bin/rea-video prefs lang vi
.venv/bin/rea-video prefs ocr_lang vi
.venv/bin/rea-video prefs asr_lang vi
.venv/bin/rea-video prefs vlm off         # mặc định offline
.venv/bin/rea-video memory                # tuỳ chọn + sửa đổi đã ghi nhớ
```

## Giới hạn cần nhớ

- Báo cáo tiếng Việt còn một phần chuỗi chưa dịch hiển thị tiếng Anh (đo bằng `scripts/i18n_coverage.py`, xem `vi-en-status.md`).
- OCR/ASR tiếng Việt đã có model ghim sẵn và kiểm chứng trên dữ liệu tổng hợp có dấu; chưa kiểm chứng trên video tiếng Việt thật, model là bản cộng đồng chọn có điều kiện (xem `vi-ocr-asr.md`).
- Video tải từ nền tảng đã bị nén mất bằng chứng nhiễu/metadata: kết luận quay thật/AI cần rà soát bằng mắt.
- Một lần xử lý một video; không chuyên series nhiều tập.
- Chỉ làm lại bằng tư liệu có quyền sử dụng; tuân thủ quy định gắn nhãn nội dung AI khi đăng.
