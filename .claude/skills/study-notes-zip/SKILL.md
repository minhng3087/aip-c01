---
name: study-notes-zip
description: Đóng gói bộ tài liệu ôn thi (các file HTML: index.html tổng ở gốc project + index.html của từng chương, kèm thư mục images/ của mọi chương; không gồm file .md) thành 1 file zip để upload lên server / S3 / Netlify / GitHub Pages hoặc gửi cho người khác. Tự build lại index.html từ các file .md trước khi nén và kiểm tra không thiếu ảnh. Dùng khi người dùng nói "nén zip", "đóng gói", "xuất zip", "tạo file zip để upload", "zip index.html và ảnh", "package tài liệu", "zipにまとめて", kể cả khi chỉ nói "chuẩn bị để upload lên server".
---

# Đóng gói tài liệu ôn thi thành file zip

## Mục đích
`index.html` ở gốc project đã nhúng sẵn nội dung của mọi file .md (do `build_index.py` tạo). Để xem được trên server chỉ cần file HTML và các thư mục `<chương>/images/`. Skill này chỉ gom `index.html` tổng và thư mục ảnh vào 1 file zip (`index.html` riêng trong thư mục chương là bản cũ, không đưa vào), **không đưa file .md vào zip**, giữ nguyên cấu trúc thư mục để giải nén ra là upload được ngay.

## Cách làm
1. Chạy từ thư mục gốc project:
   ```
   python .claude/skills/study-notes-zip/scripts/package_zip.py --smart
   ```
   - Script tự chạy `build_index.py` trước, để `index.html` khớp với các file .md mới nhất.
   - "Chương" là thư mục con có `00_index.md`.
   - Kết quả: `dist/study_notes_YYYYMMDD.zip`, trong zip có `index.html` ở gốc và `<chương>/images/...`.
   - Mặc định ảnh được nén sang **WebP** (thu nhỏ nếu rộng hơn 1600px) **chỉ trong zip**, ảnh gốc trong project giữ nguyên; đường dẫn ảnh trong các file HTML trong zip được đổi sang `.webp`. Cần Pillow (`pip install pillow`).
   - `--smart`: chọn quality riêng cho từng ảnh (quality thấp nhất mà SSIM so với ảnh gốc vẫn ≥ 0.97, hoặc WebP lossless nếu nhỏ hơn), vẫn giữ rộng 1600px. Zip nhẹ hơn khoảng 40% so với quality 80 dùng chung, nhưng chạy lâu hơn (vài phút). Cần thêm `numpy` + `scikit-image`; nếu máy chưa có (exit code 2 báo thiếu) thì hỏi người dùng có muốn cài không, hoặc chạy lại không có `--smart`.
2. Tùy chọn (chỉ dùng khi người dùng yêu cầu):

| Tùy chọn | Khi nào dùng |
|---|---|
| `--no-build` | Người dùng muốn giữ nguyên `index.html` hiện có, không build lại |
| `--no-optimize` | Người dùng muốn giữ ảnh PNG gốc (zip sẽ nặng hơn khoảng 3–4 lần) |
| `--ssim <0-1>` | Dùng với `--smart`. Người dùng muốn zip nhẹ hơn (giảm, vd 0.95) hoặc ảnh nét hơn (tăng, vd 0.98). Mặc định 0.97 |
| `--max-width <px>` / `--quality <0-100>` | Người dùng muốn zip nhẹ hơn nữa (giảm) hoặc ảnh nét hơn (tăng). Mặc định 1600px / 80. `--quality` bị bỏ qua khi có `--smart` |
| `--name <tên>` | Người dùng muốn đặt tên file zip khác |
| `--out <thư mục>` | Người dùng muốn đặt zip ở thư mục khác `dist/` |

3. Đọc output của script:
   - Exit code 0: đóng gói xong, mọi ảnh được tham chiếu đều có trong zip.
   - Exit code 1: có dòng `MISSING ...` là ảnh mà `index.html` tham chiếu nhưng không có file. Báo cho người dùng danh sách này, không tự xóa link hay tự tạo ảnh.
   - Exit code 2: thiếu `build_index.py` / `index.html` hoặc build lỗi. Báo lỗi cho người dùng.

## Báo cáo cho người dùng
- Đường dẫn file zip, dung lượng, số chương, số file mỗi chương.
- Nhắc ngắn gọn:
  - Giải nén rồi upload toàn bộ nội dung (giữ cấu trúc thư mục), mở `index.html` là xem được.
  - Người xem cần có mạng vì marked / mermaid được tải từ CDN.
  - Slide gốc ghi "strictly for personal use only": nên để chế độ riêng tư / giới hạn người xem, không công khai.
- Không tự upload zip lên dịch vụ bên ngoài nếu người dùng chưa yêu cầu rõ.
