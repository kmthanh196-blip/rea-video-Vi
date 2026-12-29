# Trạng thái bản fork Việt/Anh

Cập nhật: 2026-12-29. Nguồn upstream: `JuneYaooo/rea-video` commit `fc2879f92e7392311aa312bbba2fe5c1a7c30362`. Bản local tại `~/workspace/rea-video-vi`, nhánh `feat/vi-en`. **Chưa fork/push lên GitHub** (fork qua MCP bị 403; chờ fork thủ công rồi đẩy nhánh này lên).

## Đã làm

### Nền tảng i18n

- `rea_video/i18n.py` viết lại tương thích ngược: `LANGS = ("vi", "en", "zh")`, mặc định `vi`, chuẩn hoá `vi-VN`/`en-US`/`zh-CN` (cả dấu gạch dưới), ngôn ngữ báo cáo và ngôn ngữ CLI tách nhau, fallback **vi → en → zh** (báo cáo tiếng Việt không lẫn tiếng Trung khi có tiếng Anh).
- `T(zh, en, vi=...)`, `U(zh, en, vi=...)`, `LangDict(zh, en, vi=...)`: điểm gọi cũ không phải sửa; tiếng Việt lấy từ `vi=` hoặc catalog `rea_video/locales/vi.py` khoá theo chuỗi tiếng Anh.
- CLI `--lang vi|en|zh` (kể cả `vi-VN`), `prefs lang`, `$REA_VIDEO_LANG`; mặc định decompose/báo cáo/summary là `vi` thay vì `zh`. Gói breakdown cũ không có trường `lang` sẽ hiển thị tiếng Việt khi mở lại.
- Trợ giúp CLI tiếng Việt đầy đủ theo khoá của bản tiếng Anh (`rea_video/cli_vi.py`, 160 khoá), nối vào `localize()`; thiếu khoá thì dự phòng tiếng Anh.
- Mô tả tuỳ chọn `prefs` tiếng Việt; `prefs lang vi-VN` lưu thành `vi`.
- VLM được hướng dẫn viết mô tả/bằng chứng tiếng Việt, prompt tạo hình giữ tiếng Anh (`prompt_lang_note`).

### Coverage dịch (đo thật, không tuyên bố quá mức)

Đo bằng `python3 scripts/i18n_coverage.py` (phân tích AST, không chạy package):

- Phase 1: 318/1.664 lượt gọi (19,1%), 258/1.392 chuỗi duy nhất (18,5%).
- Phase 2 dịch thêm 764 chuỗi duy nhất (generation/plan, videomd/report, aspects quay-sáng-màu, classify/pipeline, production/playbook/packaging) + 31 nhãn `LangDict`: **1.202/1.664 lượt gọi (72,2%), 1.022/1.392 chuỗi duy nhất (73,4%)**; dự phòng tiếng Anh 376 lượt gọi, chuỗi động f-string 86.
- Theo file: report.py 356/356, generation.py 152/156, videomd.py 85/89, plan.py 52/54, production.py 105/110, playbook.py 97/97, pipeline.py 68/68, classify.py 37/37, aspects lighting/grade/camera/framing/editing gần như đủ.
- Phần còn tiếng Anh chủ yếu: cli.py (thông báo lỗi chi tiết), dance.py, moments.py, sound_source.py, memory.py, remake.py, drive.py, layers.py và chuỗi động f-string.

Kiểm chứng thực tế: chạy decompose offline trên video tổng hợp 3 giây cho kết luận "dựng bằng code / mẫu 100%", tiêu đề báo cáo và bảng chính tiếng Việt.

### OCR/ASR tiếng Việt

- `--ocr-lang vi`, `--asr-lang vi`, `prefs ocr_lang/asr_lang vi` ở mọi lớp validation; extra tuỳ chọn `ocr-vi`/`asr-vi` (không cài nặng mặc định). **Không** đọc/nghe bằng model Trung/Anh/SenseVoice đội lốt tiếng Việt.
- OCR: recognizer PP-OCRv5 fine-tune tiếng Việt (`dekthedev/...`, Apache-2.0 khai báo, dict 926 mục đủ dấu), ghim commit Hugging Face + SHA-256 model/dict, tải ~8 MB lần đầu. Model chính thức PP-OCR Latin/v6 bị loại vì dict thiếu phần lớn dấu tiếng Việt. Kiểm chứng: 384 dòng phụ đề tổng hợp, đúng nguyên dòng 98,2%, CER 0,04%; full pipeline RapidOCR 4/4 dòng đúng kể cả JPEG 65.
- ASR: Zipformer2 transducer int8 (`dangvansam/viet-asr`, Apache-2.0 khai báo cho model), ghim commit + SHA-256 từng file, tải ~78 MB lần đầu, beam search như benchmark tác giả. Bản hynt/sherpa chính thức bị loại vì CC BY-NC-ND-4.0. Kiểm chứng: 6 câu audio tổng hợp Piper, dấu giữ nguyên, WER 9,2% ngoài câu số viết dạng chữ số.
- Override vẫn còn: `REA_OCR_REC_MODEL`/`REA_OCR_REC_KEYS`, `REA_ASR_VI_MODEL_DIR`. Chi tiết, nguồn, checksum, giới hạn: `docs/vi-ocr-asr.md`.
- Chưa kiểm chứng trên video tiếng Việt thật; cả hai model là bản cộng đồng chọn có điều kiện.

### Tài liệu/skill cho Kiu

- `README.md` tiếng Việt (bản Anh giữ ở `README.en.md`), `docs/workflow-vi.md`, `docs/vi-ocr-asr.md`, `docs/security-audit-vi.md`, file này.
- `skills/rea-video/SKILL.md` viết lại tiếng Việt: mặc định vi, offline trước, chỉ dùng VLM ngoài khi được phép, prompt tạo hình tiếng Anh kèm giải thích vi, cấm pipe-to-shell và quảng bá tài trợ.
- Xoá tài liệu sponsor ChatCut/Doubao khỏi skill; `remake-tools.md` trung lập, không link referral.
- Một số `references/*.md` kỹ thuật vẫn tiếng Trung/Anh upstream.

### Bảo mật

Audit tĩnh đầy đủ và biện pháp đã sửa/chưa sửa: `docs/security-audit-vi.md`. Đã sửa gồm gỡ sponsor/pipe-to-shell, allowlist `.env`, bắt buộc HTTPS cho endpoint VLM/Gemini, Codex reader read-only bỏ web search mặc định, chống symlink khi dọn gói, `safe_join` chống path traversal cho asset, chặn trên dependency, `fetch` chỉ HTTPS + trần dung lượng. Phase 2 thêm **chế độ offline** (`--offline`/`prefs offline on`/`REA_VIDEO_OFFLINE=1`): chặn tập trung ở `util.fetch()` mọi tải model (kể cả khuôn mặt ~230 KB), depth model chỉ dùng cache cục bộ, chặn VLM/Gemini/agent reader bên ngoài và remake qua capsule (trừ dry-run); cache khớp SHA-256 và endpoint localhost vẫn dùng được.

### Kiểm thử

- `.venv/bin/python -m pytest -q`: **51 passed** (i18n vi/en/zh + toàn vẹn placeholder catalog, fallback, chuẩn hoá locale, prefs/CLI validation, OCR/ASR vi routing + spec model ghim, offline chặn tải/gọi ngoài, hardening bảo mật). Không test nào cần mạng/model.
- Kiểm chứng model thật ngoài test suite (venv thử riêng, dữ liệu tổng hợp): OCR/ASR tiếng Việt như trên; decompose đầu-cuối `--offline --ocr-lang vi --asr-lang vi` trên video tổng hợp 3,4 giây (phụ đề cháy + thoại Piper): OCR đọc đúng nguyên văn phụ đề (độ tin cậy 0,999), ASR chép đúng nguyên văn câu thoại, báo cáo/`VIDEO.md` tiếng Việt, model khuôn mặt thiếu cache bị chặn tải đúng chế độ offline và suy giảm an toàn.
- Chạy thử decompose offline video tổng hợp: thành công, kết luận và tiêu đề tiếng Việt.
- Chưa chạy: eval upstream (không có nhãn trong repo), VLM thật, video tiếng Việt thật, capsule-cinema.

## Cách Kiu dùng

```bash
cd ~/workspace/rea-video-vi
.venv/bin/rea-video prefs lang vi
.venv/bin/rea-video decompose <video> -o out/<tên> --lang vi --offline --ocr-lang vi --asr-lang vi
.venv/bin/rea-video review out/<tên> --by <tên/model>
.venv/bin/rea-video apply-review out/<tên> --by <tên/model> --lang vi
.venv/bin/rea-video summary out/<tên>/breakdown.json
```

Đọc `VIDEO.md` + `video/` để trả lời, `report.html` để gửi người dùng. Chỉ thêm `--vlm` khi Khong cho phép gửi khung hình/clip ra dịch vụ ngoài và đã nói rõ gửi đi đâu.

## Giới hạn còn lại

1. Coverage dịch 73,4% chuỗi duy nhất; phần còn lại (cli/dance/moments/sound_source/memory/remake/drive/layers + f-string động) vẫn dự phòng tiếng Anh.
2. OCR/ASR tiếng Việt là model cộng đồng chọn có điều kiện, mới kiểm chứng dữ liệu tổng hợp; provenance dữ liệu huấn luyện ASR chưa công bố chi tiết, text huấn luyện OCR có thành phần CC BY-SA.
3. Chưa có lockfile kèm hash; script cài đặt gốc chưa viết lại; một số hardening còn dở (xem audit).
4. Font storyboard/PDF với dấu tiếng Việt chưa kiểm chứng trên video thật.
5. Chưa fork/push GitHub (người dùng muốn tên `Rea-video-Vi`; parent xử lý việc đẩy sau phase 2).

## Bước tiếp theo

1. Khong fork thủ công `JuneYaooo/rea-video` trên GitHub (hoặc cấp quyền cho integration), chọn repo cho Muse truy cập, rồi đẩy nhánh `feat/vi-en` lên; giữ upstream remote để đồng bộ.
2. Kiểm tra OCR/ASR trên video tiếng Việt thật có phụ đề/thoại (nhiều vùng miền, nhạc nền, nén mạnh), đo lỗi dấu/WER.
3. Dịch tiếp phần còn lại: cli.py, dance.py, moments.py, sound_source.py, memory.py, remake.py, drive.py, layers.py và chuỗi f-string động; chạy coverage sau mỗi đợt.
4. Hoàn thiện hardening còn lại (lockfile hash, script cài đặt, safe_join đồng loạt, pin depth model).
5. Kiểm thử video thật: quay thật tiếng Việt, AI, motion graphics, MV; đối chiếu báo cáo vi/en trên cùng video.
