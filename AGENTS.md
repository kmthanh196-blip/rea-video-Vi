# rea-video bản fork Việt/Anh — hướng dẫn cho agent

- Người dùng chính: Kiu (agent làm việc bằng tiếng Việt) cho Khong. Mặc định tiếng Việt, dự phòng tiếng Anh, tiếng Trung chỉ tương thích cũ.
- Phân tích video: đọc `skills/rea-video/SKILL.md` trước, chạy offline trước, rà soát shot độ tin cậy thấp bằng mắt. Chỉ bật VLM ngoài khi người dùng cho phép gửi khung hình/clip ra ngoài.
- Cài đặt trong venv/pipx cách ly. Không chạy `scripts/install_skill.sh` (liên kết vào thư mục agent toàn cục) nếu người dùng chưa đồng ý. Không cài phần mềm bằng ống dẫn script từ mạng vào shell. Không quảng bá nhà tài trợ/link referral.
- Phân công thư mục:
  - `skills/rea-video/`: skill cho agent (quy trình + references)
  - `rea_video/`: CLI và logic phân tích; `rea_video/locales/vi.py` là catalog tiếng Việt, `rea_video/cli_vi.py` là trợ giúp CLI tiếng Việt
  - `docs/`: tài liệu cho người; `docs/workflow-vi.md`, `docs/vi-en-status.md`, `docs/vi-ocr-asr.md`, `docs/security-audit-vi.md` là tài liệu chính của bản fork
  - `tests/`: test của bản fork, được commit (khác upstream)
- Phát triển:
  - Môi trường: `python3 -m venv .venv && .venv/bin/pip install -e ".[ocr,dev]"`
  - Sau thay đổi: `.venv/bin/python -m pytest -q` và `python3 scripts/i18n_coverage.py`; ghi số coverage thật vào `docs/vi-en-status.md`, không tuyên bố quá mức.
  - Chuỗi hiển thị mới: thêm bản dịch vào catalog tiếng Việt (khoá là chuỗi tiếng Anh) hoặc `vi=` tại điểm gọi; fallback vi → en → zh.
  - OCR/ASR tiếng Việt: không tự thay model ngôn ngữ khác; xem `docs/vi-ocr-asr.md`.
- Bảo mật: không commit khoá; `.env` chỉ nạp biến thuộc rea-video; endpoint ngoài bắt buộc HTTPS; xem `docs/security-audit-vi.md` trước khi thêm kết nối mạng/model mới.
- Giấy phép Apache-2.0, giữ `LICENSE`/`NOTICE`/ghi công upstream JuneYaooo.
