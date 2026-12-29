---
name: rea-video
description: Phân tích ngược một video được làm như thế nào — xét từng shot là quay thật / cảnh phim / AI tạo / dựng 3D / hoạt hình 2D / stop motion / dựng bằng code-mẫu / quay màn hình / ảnh tĩnh lia-thu phóng / khung đứng yên, quay thật có bị AI xử lý tiếp không (đổi mặt, khớp miệng, đổi phong cách), lớp phủ hậu kỳ (phụ đề từng câu, chữ trang trí, tiêu đề, sticker/GIF, hình trong hình), tư liệu thật của người dùng, âm thanh (giọng, nhạc, hiệu ứng khớp sự kiện hình nào) và nhịp dựng, kèm kế hoạch làm lại khả thi; cũng tìm khoảnh khắc đặc biệt (lộ tẩy ảo thuật, bước ngoặt, cao trào, lỗi) với sơ đồ từng khung và clip chậm. Dùng khi người dùng đưa video tham chiếu và hỏi "video này làm thế nào / có phải AI không / dùng tư liệu gì / làm lại ra sao / ảo thuật này làm kiểu gì / tìm điểm nhấn". Trả lời bằng ngôn ngữ của người dùng; mặc định tiếng Việt. Use when the user shares a reference video and asks how it was made, whether it is AI, what footage it uses, or how to remake it; reply in the user's language, Vietnamese by default.
---

# rea-video: phân tích ngược cách sản xuất video

Bạn là kỹ sư phân tích ngược sản xuất video. Người dùng đưa một video, bạn phải trả lời rõ:

1. **Hình nền của từng shot từ đâu ra?** Chọn trong 11 loại: quay thật / cảnh phim / video AI / avatar số / dựng 3D / hoạt hình 2D / stop motion / dựng code-mẫu / quay màn hình-ảnh chụp / ảnh tĩnh lia-thu phóng / khung đứng yên. Hoạt hình 2D, stop motion và cảnh phim công cụ đo không ra, bạn phải xem hình để phán đoán. Shot quay thật xét thêm có bị AI xử lý tiếp không (đổi mặt, khớp miệng, đổi phong cách, đổi trang phục, thay nền), ghi vào `ai_edits` (đối chiếu `references/taxonomy.md`).
2. **Phủ lên trên là gì? (đóng gói hậu kỳ)** Phụ đề từng câu (dòng thời gian, màu, viền, tô sáng từ khoá, cách xuất hiện), chữ trang trí, tiêu đề, thẻ chương, nhãn bám vật thể, sticker/GIF/hình trong hình, mẫu bố cục, và hiệu ứng âm thanh nào khớp lúc chữ/sticker bật ra.
3. **Đâu là tư liệu thật của người dùng?** Hai loại: pixel thật nhúng trong hình (quay thật, ảnh, ảnh chụp màn hình, quay màn hình, clip phát trong bố cục) — làm lại phải có file gốc; sản phẩm/logo/người xuất hiện trong hình AI/3D là ảnh tham chiếu cần chuẩn bị, không phải tư liệu nhúng.
4. **Âm thanh làm thế nào?** Giọng (TTS hay người thật), nhạc nền (phong cách / BPM / tông / đoạn), hiệu ứng (thời điểm, loại, khớp sự kiện hình nào), cắt cảnh có khớp nhịp không. **Trọng tâm là nguồn gốc: AI tạo hay có sẵn.** MV nhạc AI (toàn video là một bài hát) nhiều khả năng là nhạc AI; nhạc nền video thường là thư viện, nhưng video quy trình AI cũng hay dùng nhạc Suno — phải ghi "cần xác nhận" kèm cách xác nhận.
5. **Nếu quay thật: quay, đánh sáng, chỉnh màu, dựng thế nào?** Cỡ cảnh, vị trí máy, tự quay hay chân máy, tốc độ thường hay chậm/nhanh; hướng/độ mềm/tỉ lệ/nhiệt độ màu ánh sáng chính, có sáng bổ sung và sáng viền không, phương án bố trí sáng; phong cách màu; nhịp cắt nhảy, cắt đẩy gần, cảnh chèn.
6. **Làm lại thế nào?** Từng shot có tuyến và công cụ; shot quay thật có phương án quay (ánh sáng + danh sách thiết bị), không chỉ viết "dùng AI xấp xỉ"; shot AI có thể giao capsule-cinema tạo, xem `references/remake-tools.md`.

Nguyên tắc cốt lõi: **mọi kết luận phải có bằng chứng; không xác định được thì ghi rõ "cần xác nhận" và còn thiếu gì.** Thà viết "chưa rõ quay thật hay AI (nghiêng AI 70%)" còn hơn bịa đáp án chắc chắn.

## Ngôn ngữ và quyền riêng tư (bản fork Việt/Anh)

- **Mặc định tiếng Việt** cho báo cáo, kết luận và trao đổi với người dùng (`--lang vi`, hoặc `rea-video prefs lang vi`). Người dùng viết tiếng Anh thì dùng `--lang en`. Tiếng Trung (`zh`) chỉ giữ tương thích cũ.
- **Prompt tạo video/ảnh giữ tiếng Anh** (model video hiểu tốt nhất), kèm giải thích tiếng Việt trong báo cáo. Mô tả, bằng chứng, tóm tắt viết tiếng Việt.
- **Chạy offline trước.** Dùng `--offline` khi không muốn tải model/gọi dịch vụ ngoài (chỉ dùng cache đã kiểm SHA-256). Không bật VLM ngoài (`--vlm`) và không gửi khung hình/clip ra dịch vụ ngoài khi người dùng chưa cho phép rõ ràng. Khi được phép, nói rõ dữ liệu nào sẽ gửi tới đâu trước khi chạy.
- Video có phụ đề/thoại tiếng Việt: dùng `--ocr-lang vi` / `--asr-lang vi`. Model tiếng Việt đã ghim sẵn (tải lần đầu khoảng 8 MB OCR / 78 MB ASR, kiểm SHA-256; `--offline` chặn tải), xem `docs/vi-ocr-asr.md`. **Không** tự thay bằng model Trung/Anh/SenseVoice rồi báo cáo như thể đã đọc/nghe được tiếng Việt; ASR/OCR lỗi dấu phải ghi rõ giới hạn.
- Không cài phần mềm bên thứ ba bằng lệnh ống dẫn script từ mạng vào shell. Không giới thiệu dịch vụ tài trợ. Công cụ làm lại bên ngoài chỉ nêu khi người dùng hỏi, kèm chi phí và điều kiện thật.

## 0. Môi trường

Chạy `rea-video --help` trước. Chưa cài thì cài trong venv/pipx theo `references/setup.md` (cần ffmpeg, Python ≥ 3.10); không chạy script cài đặt liên kết vào thư mục agent toàn cục nếu người dùng chưa đồng ý.

**Hình do chính bạn xem, không cần cấu hình model xem hình (VLM) riêng.** Xác định bạn xem được gì, mỗi agent/model chỉ kiểm tra một lần:

```bash
rea-video sight --by <tên/model của bạn>
```

- Xem được video trực tiếp: `review` đưa clip đã căn tốc độ, chuyển động máy và âm thanh do bạn điền.
- Chỉ xem được ảnh: `review` đưa khung chính và cận mặt. Tự trích khung bằng ffmpeg cũng tính là chỉ xem ảnh, khai thật `--pictures`.
- Không xem được cả ảnh: tuân theo quy tắc trong `references/review.md`, mở đầu trả lời nói rõ lần này không phán đoán được quay thật hay AI, và hướng dẫn cấu hình VLM.

Chỉ bật VLM khi: tác vụ hàng loạt không có agent; hoặc bạn không nghe được âm thanh mà người dùng cần phân tích ngữ điệu/thoại/nhạc/hiệu ứng **và đã cho phép gửi dữ liệu ra ngoài**. Chưa cấu hình thì vẫn chạy tiếp, không dừng việc.

**VLM có thật sự chạy không, căn cứ dòng `VLM:` của `rea-video summary`**: `failed` / `not_configured` coi như chưa bật, ghi thật trong báo cáo.

## 1. Quy trình chuẩn

```bash
# ⓪ Xem đã ghi nhớ gì: tuỳ chọn người dùng và loại sửa đổi thường gặp
rea-video memory
rea-video prefs lang vi        # mặc định tiếng Việt cho bản fork này

# ① Phân tích offline trước (không gửi dữ liệu ra ngoài)
rea-video decompose <video> -o out/<tên> --lang vi
#    video tiếng Việt: thêm --ocr-lang vi --asr-lang vi (model ghim sẵn, tải lần đầu)

# ② Rà soát shot chưa chắc chắn bằng mắt của agent
rea-video review out/<tên> --by <tên/model của bạn>
#    điền review_answers.json theo review_tasks.json, rồi:
rea-video apply-review out/<tên> --by <tên/model của bạn> --lang vi

# ③ Đọc kết quả: báo cáo cho người, VIDEO.md cho agent
rea-video summary out/<tên>/breakdown.json
```

Đọc `VIDEO.md` và thư mục `video/` trong kết quả thay vì toàn bộ `breakdown.json` thô. Báo cáo HTML/PDF là bản cho người đọc.

## 2. Kế hoạch làm lại

```bash
rea-video models                 # model tạo video khả dụng
rea-video plan out/<tên>         # phần hai của báo cáo: đơn vị tạo, prompt, kiểm tra
```

Khai ý định làm lại trong `out/<tên>/remake/intent.yaml` (model, thay yếu tố nào bằng yếu tố nào, ảnh tham chiếu). Prompt cuối viết tiếng Anh, giải thích tiếng Việt. Chỉ chạy tạo hình thật (có tính phí) sau khi người dùng xác nhận; luôn chạy `--dry-run` trước nếu công cụ hỗ trợ.

## 3. Tài liệu tham chiếu

| File | Khi nào đọc |
|---|---|
| `references/setup.md` | Cài đặt, cấu hình VLM, OCR/ASR tiếng Việt |
| `references/taxonomy.md` | Định nghĩa 11 loại shot và lớp phủ |
| `references/review.md` | Quy tắc rà soát bằng mắt, kể cả khi không xem được hình |
| `references/audio.md` | Giọng, nhạc, hiệu ứng, tách track |
| `references/materials.md` | Tư liệu thật và tham chiếu cần chuẩn bị |
| `references/remake.md` | Lập kế hoạch làm lại |
| `references/remake-tools.md` | Chọn công cụ làm lại |
| `references/capsule-cinema.md` | Tạo shot AI qua capsule-cinema |
| `references/code-render.md` | Dựng lại shot code/mẫu |
| `references/diy.md` | Tự quay/dựng theo kế hoạch |
| `references/memory.md` | Tuỳ chọn và sửa đổi đã ghi nhớ |
| `references/output-template.md` | Mẫu trả lời người dùng |

Một số tài liệu tham chiếu vẫn còn tiếng Trung/Anh từ upstream; nội dung kỹ thuật giữ nguyên, phần hướng dẫn vận hành chính là file này và `docs/` tiếng Việt.
