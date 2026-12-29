# OCR và ASR tiếng Việt

Trạng thái thật (phase 2, 2026-12-29): **đã có model tiếng Việt thật được ghim sẵn cho cả OCR và ASR**, tải tự động lần đầu khi tính năng được bật (không tải khi `--offline`), kiểm SHA-256 trước khi dùng, chạy CPU cục bộ, không gửi dữ liệu ra ngoài. Cả hai đều là model cộng đồng được chọn có điều kiện — không phải model chính thức của PaddleOCR/RapidOCR hay k2-fsa — và đã kiểm chứng trên dữ liệu tổng hợp tiếng Việt có dấu (số liệu dưới đây), chưa kiểm chứng trên video tiếng Việt thật của người dùng.

## OCR tiếng Việt — model đã chọn

- Model: `dekthedev/PP-OCRv5-mobile-rec-vi-synth-RK3588`, bản fine-tune từ `PaddlePaddle/latin_PP-OCRv5_mobile_rec`, khai báo giấy phép **Apache-2.0** (cùng giấy phép base model). Dữ liệu text huấn luyện lấy từ Wikipedia tiếng Việt (CC BY-SA 4.0) theo model card — ghi nhận tại đây; không tự khẳng định mọi rủi ro giấy phép dữ liệu đã biến mất.
- Ghim: commit Hugging Face `6bf8e49a3e20eefc3b1f719b49038d22cba57706`.
  - `ppocrv5_vi_rec.onnx` — 8.068.048 byte — SHA-256 `7b024adc9b764447ed81704bf845c84ceb493bdf69b2f0053af2d29c184b84a3`
  - `vi_dict.txt` — 2.976 byte, 926 mục — SHA-256 `0081e7f08724242c40ca7be750260c158c2431a120db5f7e1bdff8a5afaba76d`
- Dict chứa đủ chữ tiếng Việt có dấu thường và hoa (kiểm tra tự động lúc đánh giá: không thiếu ký tự nào trong bộ à–ỵ/À–Ỵ). Detector vẫn là model đóng gói của RapidOCR; recognizer thay qua `rec_model_path` + `rec_keys_path` (cả `rapidocr-onnxruntime` lẫn `rapidocr` 3.x).

### Vì sao không dùng model chính thức PP-OCR Latin/v6

Tài liệu PaddleOCR liệt kê tiếng Việt trong nhóm Latin, nhưng dict của `latin_PP-OCRv5_mobile_rec` thiếu 90/134 chữ tiếng Việt có dấu (toàn bộ block U+1EA0–U+1EF9); PP-OCRv6 thiếu khoảng 88. Model không có output class cho các ký tự đó nên xóa ký tự (`một` → `mt`). Giấy phép/URL/SHA của bản chính thức đều tốt, nhưng **không xuất được dấu tiếng Việt** nên không chọn. VietOCR đúng dấu nhưng là kiến trúc encoder–decoder PyTorch ~145–152 MB, không cắm trực tiếp vào RapidOCR; để làm phương án dự phòng. BetterRecall-OCR-2.0-Lite hứa hẹn trên chữ màn hình nhưng giấy phép weights chưa rõ — chưa chọn.

### Kiểm chứng thật (dữ liệu tổng hợp)

Recognizer chạy trực tiếp (onnxruntime CPU) trên 384 dòng phụ đề tổng hợp: 8 câu tiếng Việt có dấu × 4 font (Noto Sans, DejaVu Sans, thường/đậm) × 2 cỡ chữ × 3 nền (đen, gradient, nhiễu) × có/không nén JPEG chất lượng 70.

- Đúng nguyên dòng: **377/384 (98,2%)**; CER **0,04%**; độ tin cậy trung bình 0,990; ~67 ms/dòng.
- 7 lỗi còn lại chủ yếu mất một chữ cái/dấu (`chiếc`→`ciếc`, `thể`→`thế`, `sắc`→`sác`) và mất một chữ số trong `1.299.000`.
- Full pipeline RapidOCR (detector + recognizer vi + dict) trên frame 1280×720 có phụ đề: 4/4 dòng đúng nguyên văn, kể cả sau nén JPEG 65; kiểm chứng thêm qua chính `rea_video.overlay.get_ocr()` ở chế độ offline với cache đã ghim: đúng nguyên văn.
- Benchmark của tác giả model trên VinText (biển hiệu, đúng dấu): word accuracy 72,0–77,0 so với 41,0–44,3 của stock Latin. Đây là số tự báo cáo, miền dữ liệu khác phụ đề video.

Giới hạn: dữ liệu tổng hợp sạch hơn video thật; chưa đo trên phụ đề cháy mờ, chữ trang trí nhiều màu, video nén mạnh. Model mới, ít người dùng; benchmark độc lập còn ít.

### Cách dùng / ghi đè

```bash
.venv/bin/pip install -e ".[ocr-vi]"
.venv/bin/rea-video decompose video.mp4 -o out/video --lang vi --ocr-lang vi
# hoặc: rea-video prefs ocr_lang vi
```

Lần đầu tải khoảng 8 MB về `$REA_VIDEO_MODELS` (mặc định `~/.cache/rea-video/models`), kiểm SHA-256 rồi mới dùng. `--offline` chặn tải; cache đã kiểm chứng vẫn dùng được. Muốn dùng recognizer của riêng bạn: đặt `REA_OCR_REC_MODEL` (ONNX tương thích RapidOCR/PP-OCR) và, nếu model không nhúng sẵn bảng ký tự, `REA_OCR_REC_KEYS` trỏ tới file dict. Model tự cấu hình không có checksum ghim — chỉ dùng nguồn tin cậy.

## ASR tiếng Việt — model đã chọn

- Model: `dangvansam/viet-asr`, Zipformer2 transducer 85,8M tham số, bản int8, từ vựng BPE 8192 có chữ hoa/dấu câu/số viết dạng chữ số. Khai báo **Apache-2.0 cho SDK và model**. Huấn luyện bằng icefall/k2, giải mã kiểm chứng với sherpa-onnx theo model card; thành phần dữ liệu huấn luyện không được công bố chi tiết — đây là rủi ro provenance còn lại.
- Ghim: commit Hugging Face `fe418359e096585707032c023cb4c0b0ff67f43e`, thư mục `int8/`:
  - `encoder.int8.onnx` — 72.828.389 byte — SHA-256 `571b7801b887b1ec65630ef3adcf6c3fed610ccdaf4b8c4f8af9d2bbe558331d`
  - `decoder.int8.onnx` — 4.478.997 byte — SHA-256 `7158b5a057fc56a03df5a95ebc5307d5a58bd67c3180b80c4068056104a9d41c`
  - `joiner.int8.onnx` — 4.228.494 byte — SHA-256 `857ed7495ac0d7b109fe881a45ed56e0b54de279adc35c9364bfc721358f599a`
  - `tokens.txt` — 106.912 byte — SHA-256 `bcf511255ff5a63c6572885accac84265203fba0be304b7243cb912c3975d1e4`
- Giải mã `modified_beam_search`, `max_active_paths=4` như cấu hình benchmark của tác giả; cắt câu bằng Silero VAD như các ngôn ngữ khác, có đệm lặng 0,3 giây quanh đoạn nói (tránh mất từ đầu câu).

### Ứng viên đã loại

- `hynt/Zipformer-30M-RNNT-6000h` (bản sherpa-onnx chính thức đóng gói `sherpa-onnx-zipformer-vi-30M-int8-2026-02-09`): giấy phép **CC BY-NC-ND-4.0** — phi thương mại, không phái sinh. Không ghim làm mặc định của fork.
- PhoWhisper (VinAI, BSD-3-Clause): chất lượng tốt nhưng bản ONNX là chuyển đổi cộng đồng, kiến trúc Whisper cần adapter riêng, bản small int8 khoảng 293 MB; để làm phương án dự phòng nếu cần độ chính xác cao hơn.
- SenseVoice mặc định không có tiếng Việt và sẽ bịa thành ngôn ngữ khác — `vi` không bao giờ rơi về SenseVoice.

### Kiểm chứng thật (audio tổng hợp)

Audio tổng hợp bằng Piper TTS giọng `vi_VN-vais1000-medium` (chỉ dùng để kiểm chứng, không phải dependency), 6 câu tiếng Việt có dấu, tổng khoảng 16 giây:

- Qua chính `rea_video.speech.transcribe(..., language="vi")` ở chế độ offline với cache đã ghim: cả 6 câu nhận dạng được, dấu tiếng Việt giữ nguyên trong mọi kết quả.
- WER thô 14/78 từ (17,9%), trong đó một câu số bị viết thành `1.299.000 đồng` thay vì đọc thành chữ — đúng ngữ nghĩa, tính là lỗi WER. Loại câu số: **6/65 từ (9,2%)**. Lỗi còn lại là thay từ (`khoảnh khắc đẹp`→`khoản khắc đẹp`, `đông đúc`→`đông đảo`, mất `giấc`).
- Tốc độ giải mã trực tiếp khoảng 0,2–0,3 giây cho câu 2–3,4 giây trên CPU (4 luồng).
- Benchmark tác giả tự báo cáo (đầu ra có hoa/dấu câu so với bản chép đã định dạng): WER 15,97–27,90 trên VIVOS/Bud500/VLSP 2018–2023. Số này cao hơn WER chuẩn không định dạng và chưa được kiểm chứng độc lập.

Giới hạn: giọng tổng hợp sạch, một giọng đọc; chưa đo giọng thật nhiều vùng miền, thoại nhanh, nhạc nền, tiếng ồn. Bản chép máy không được hiệu đính; phụ đề cháy trên hình và transcript của VLM vẫn xếp trên ASR.

### Cách dùng / ghi đè

```bash
.venv/bin/pip install -e ".[asr-vi]"
.venv/bin/rea-video decompose video.mp4 -o out/video --lang vi --asr-lang vi
.venv/bin/rea-video asr video.mp4 --lang vi
# hoặc: rea-video prefs asr_lang vi
```

Lần đầu tải khoảng 78 MB model + VAD Silero (~2 MB, đã ghim từ trước) về `$REA_VIDEO_MODELS/viet-asr-zipformer-int8/`, kiểm SHA-256 từng file. `--offline` chặn tải. Muốn dùng model của riêng bạn: đặt `REA_ASR_VI_MODEL_DIR` trỏ tới thư mục transducer sherpa-onnx đủ `encoder.onnx`, `decoder.onnx`, `joiner.onnx`, `tokens.txt`; thư mục cấu hình thiếu file sẽ bị từ chối rõ ràng thay vì âm thầm tải model ghim sẵn.

## Chế độ offline

`--offline` (trước hoặc sau lệnh con), `prefs offline on`, hoặc `REA_VIDEO_OFFLINE=1`: không tự tải bất kỳ model nào (kể cả model khuôn mặt nhỏ), không gọi VLM/Gemini/agent reader bên ngoài, không chạy remake qua capsule-cinema (trừ `--dry-run`). Model đã có trong cache và khớp SHA-256 ghim vẫn dùng được; endpoint VLM trên localhost vẫn dùng được. Tính năng thiếu model sẽ suy giảm như khi tải lỗi (bỏ qua lớp đó) thay vì âm thầm lên mạng.

## Tiêu chí nhận model tiếp theo

1. Nguồn rõ ràng, giấy phép weights cho phép sử dụng/phân phối theo nhu cầu (phân biệt giấy phép code và weights).
2. URL ghim phiên bản/commit cố định + SHA-256 kiểm trước khi dùng.
3. Chạy CPU trong stack sẵn có (onnxruntime / sherpa-onnx), dung lượng hợp lý, extra tuỳ chọn.
4. Qua bài kiểm tra mẫu tiếng Việt có dấu; báo cáo CER/WER và lỗi dấu so với bản chép tay.
5. Không gửi dữ liệu ra ngoài; tôn trọng `--offline`.
