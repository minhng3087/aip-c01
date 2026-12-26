# Thiết kế: ghi chú theo từng mục

Ngày: 2026-12-26 · Trạng thái: đã duyệt

## 1. Mục tiêu

Người học ghi chú riêng ngay trên trang web, ở cấp trang, `##` và `###`, và thấy cùng nội dung trên PC lẫn điện thoại. Web vẫn là trang tĩnh trên GitHub Pages, không có server riêng và không tốn phí.

Ngoài phạm vi phiên bản đầu: trang danh sách ghi chú, tìm kiếm trong ghi chú, dán ảnh, xuất/nhập file, chia sẻ ghi chú, nhiều người dùng chung một gist.

## 2. Giao diện

Nhãn giao diện viết bằng tiếng Nhật.

| Thành phần | Hành vi |
|---|---|
| Nút 📝 | Có ở `h1`, `h2`, `h3` của trang tài liệu. Chưa có ghi chú: chỉ hiện khi rê chuột vào tiêu đề, còn màn hình cảm ứng thì luôn hiện mờ. Đã có ghi chú: luôn hiện đậm |
| Ô ghi chú | Nằm ngay dưới tiêu đề. Có ghi chú thì hiện sẵn dạng Markdown đã định dạng; bấm vào (trừ link) để sửa. Lưu trên máy khi gõ. Xóa hết chữ là xóa ghi chú |
| Thu gọn | Mỗi ghi chú có nút thu gọn; khi gọn hiện dòng đầu tiên. Ghi chú dài hơn 600 ký tự hoặc 15 dòng mặc định thu gọn. Trạng thái được nhớ trên từng máy, không đồng bộ. Khi in luôn hiện đủ |
| Soạn thảo | Thanh công cụ: in đậm (Ctrl+B), tô sáng (`==chữ==`), danh sách, bảng, sơ đồ. Bản xem trước cập nhật khi gõ, nằm bên dưới hoặc bên cạnh nếu ô rộng từ 680px. Kết thúc bằng 完了, Esc hoặc bấm ra ngoài |
| Trạng thái lưu | Hiện trong ô: 保存済み khi chưa kết nối Gist; 同期中…, 同期済み, 保存済み・同期待ち hoặc 保存済み・同期エラー khi đã kết nối |
| Xóa | Nút 削除 xóa ngay và hiện 元に戻す trong 8 giây |
| Phân loại | 分類なし, 重要, 要復習, 理解済み; đổi màu khung ghi chú |
| Bảng và sơ đồ | Bảng Markdown và khối `mermaid` được hiển thị; bấm vào sơ đồ để phóng to. Khi sửa có nút "＋ 表" và "＋ 図" chèn mẫu tại con trỏ. Sơ đồ sai cú pháp thì hiện code kèm báo lỗi |
| Dán bảng | Dán nội dung có bảng (Excel, Word, Google Sheets, trang web) hoặc chữ phân cách bằng tab thì tự đổi thành bảng Markdown. Ô gộp: chữ nằm ở ô đầu, các ô còn lại trống. Giữ xuống dòng và in đậm trong ô; bỏ màu, công thức và ảnh. Một ô đơn hoặc nội dung không có bảng thì dán như thường. Ctrl+Z hoàn tác được |
| Đánh dấu mục lục | 📝 ở cột trái (cấp trang), cột phải (cấp mục) và 全体目次 (cả hai). Trang được đánh dấu khi chính nó hoặc bất kỳ mục nào bên trong có ghi chú. Có phân loại thì thay 📝 bằng ★ (重要), ↻ (要復習), ✓ (理解済み); trang lấy loại cần chú ý nhất theo thứ tự 重要, 要復習, không phân loại, 理解済み |
| Ghi chú mất mục gốc | Tiêu đề bị đổi tên hoặc xóa: hiện ở cuối trang đó kèm tiêu đề cũ; đọc, sửa và xóa được. File bị đổi tên: ghi chú vẫn được lưu và đồng bộ nhưng không hiện trên web |
| Đồng bộ | Nút "ノート同期" ở cột trái hiện trạng thái; bấm vào mở hộp thoại có ô nhập token, nút kết nối, nút ngắt kết nối và lỗi gần nhất |

- Phím ← → không chuyển trang khi con trỏ đang ở `input`, `textarea`, vùng sửa được, hoặc khi hộp thoại đang mở.
- Ghi chú không được làm thay đổi số thứ tự tiêu đề, mục lục phải hay địa chỉ `#<trang>:<số>`. Tiêu đề viết trong ghi chú không được tính là mục của trang.
- Khi in, ẩn nút 📝 và ô đang trống; ghi chú đã có vẫn được in.

## 3. Định danh ghi chú

Một ghi chú được xác định bởi:

- `doc`: id trang, ví dụ `03_agentic_ai/05_humans_in_the_loop.md`.
- `path`: mảng tiêu đề Markdown gốc: `[]` cho cả trang, `[h2]` hoặc `[h2, h3]` cho mục. `###` đứng trước `##` đầu tiên dùng `["", h3]`.
- Nếu một `path` xuất hiện nhiều lần trong trang, từ lần thứ hai thêm ` ~2`, ` ~3`... vào phần tử cuối. Mục con của `##` bị trùng dùng tên `##` đã thêm hậu tố.

Tiêu đề lấy từ dữ liệu mục lục mà `build_index.py` đã sinh (`top.toc`), vốn cùng thứ tự với `h2`/`h3` hiển thị. Chèn hoặc đổi chỗ mục không làm lệch ghi chú, trừ các tiêu đề trùng tên trong cùng phạm vi. Đổi tên tiêu đề hoặc file làm ghi chú mất mục gốc (xem phần 2).

## 4. Dữ liệu

### Trên máy (`localStorage`)

Mọi khóa có tiền tố `aipc01.notes.`:

- `doc.<doc>`: danh sách `{path, text, base, updatedAt}`. `base` là nội dung trên gist mà máy này đã gộp hoặc gửi thành công gần nhất, rỗng nếu chưa có.
- Phân loại nằm trong dòng đầu của `text`, dạng `<!--tag:review-->`, nên được lưu và đồng bộ cùng ghi chú.
- `fold`: trạng thái thu gọn, chỉ trên máy.
- `token`, `gistId`, `lastSync`, `remoteAt` (thời điểm cập nhật của bản gist mới nhất đã thấy).

Ghi chú đã xóa được giữ với `text` rỗng cho đến khi việc xóa đồng bộ xong. Khi ghi, đọc lại khóa của trang rồi chỉ thay đúng ghi chú đó, để hai tab không đè nhau; tab khác cập nhật qua sự kiện `storage`. Nếu trình duyệt từ chối lưu (đầy hoặc bị chặn), phải báo lỗi và giữ chữ trong ô.

### Trên Gist

- Một gist secret, nhận biết qua file `aip-c01-notes.json` có nội dung `{"app":"aip-c01-notes","v":1}`.
- Mỗi trang có ghi chú là một file, tên là `doc` với `/` đổi thành `__` và đuôi thành `.json`.
- Nội dung: `{"v":1,"doc":"...","notes":[{"path":[...],"text":"...","updatedAt":"..."}]}`.
- Trang không còn ghi chú nào giữ file với `notes` rỗng.

## 5. Đồng bộ

**Kết nối:** tìm gist có file nhận biết trong toàn bộ các trang kết quả của danh sách gist. Có nhiều thì lấy cái tạo sớm nhất; không có thì tạo mới. Nếu gist khác với lần kết nối trước, đặt mọi `base` về rỗng.

**Thời điểm:** khi mở web, khi rời hoặc quay lại tab, khi có mạng lại, và 3 giây sau lần gõ cuối. Mỗi lúc chỉ có một lượt chạy; yêu cầu đến giữa chừng được gộp thành một lượt tiếp theo.

**Một lượt:** tải gist → gộp từng ghi chú, lưu trên máy và đặt `base` = R → gửi một lần các file có thay đổi → đặt `base` = nội dung đã gửi. Nhờ đặt `base` ngay khi gộp, lần gửi hỏng không làm xung đột bị gộp hai lần. Bản gist cũ hơn `remoteAt` bị bỏ qua. Chữ gõ trong lúc đang gửi không được tính là đã đồng bộ.

**Quy tắc gộp** (L = trên máy, R = trên gist, B = `base`; không tồn tại coi là rỗng), xét theo thứ tự:

| Điều kiện | Kết quả |
|---|---|
| L = R | Giữ nguyên |
| L = B | Lấy R |
| R = B | Lấy L |
| L rỗng hoặc R rỗng | Lấy bản không rỗng: nội dung vừa sửa thắng thao tác xóa |
| Còn lại | Giữ cả hai: R, vạch ngăn `--- 競合：この端末の内容 ---`, rồi L |

Phân loại được tách ra gộp riêng: máy nào đổi thì lấy bản đó, cả hai cùng đổi thì lấy bản trên máy đang gộp. Nhờ vậy chỉ đổi phân loại không gây xung đột nội dung.

Web không bao giờ xóa file trên gist, nên file của một trang bị thiếu được coi là mất ngoài ý muốn (B = rỗng) và được gửi lại, không phải là xóa ghi chú.

Nếu ô ghi chú đang được sửa mà bản gộp khác với chữ trong ô, hoãn riêng ghi chú đó (không đổi ô, không gửi) và gộp ở lượt chạy khi rời ô.

**Giới hạn đã biết:** Gist không có ghi có điều kiện. Hai máy gửi cùng một trang gần như cùng lúc có thể đè nhau; bản bị đè lấy lại từ lịch sử phiên bản của gist.

## 6. Lỗi

Trong mọi trường hợp, ghi chú trên máy được giữ và vẫn sửa được.

| Lỗi | Xử lý |
|---|---|
| Mất mạng, 5xx | Trạng thái "chờ đồng bộ"; thử lại ở thời điểm kế tiếp |
| 401 | Dừng đồng bộ, yêu cầu nhập token mới |
| 403 / 429 | Hiện lỗi. Nếu là giới hạn số lần gọi, chờ theo thời gian API trả về; nếu không, báo token thiếu quyền |
| 404 | Gist đã bị xóa hoặc không truy cập được: dừng và cho kết nối lại; không xóa ghi chú trên máy |
| File gist hỏng, sai phiên bản hoặc bị cắt bớt | Bỏ qua và báo tên file; không ghi đè file đó |

**Ngắt kết nối** xóa token khỏi máy, giữ ghi chú và `gistId`.

## 7. Bảo mật

- Token chỉ cần quyền `gist`; hướng dẫn trong giao diện nói rõ không cấp quyền khác và không nhập trên máy dùng chung.
- Token chỉ gửi trong header tới `https://api.github.com`; không đưa vào URL, log hay thông báo lỗi.
- Khi hiển thị ghi chú: HTML thô được escape (trừ `<br>`), link chỉ nhận `http`, `https`, `mailto` và `#`, ảnh Markdown không được tải. Khối `mermaid` vẽ ở mức `strict` (sơ đồ của trang giữ mức `loose` như cũ), thẻ HTML trong nhãn được escape trừ `<br>`.
- `marked` và `mermaid` cố định phiên bản đầy đủ, kèm `integrity` và `crossorigin`.
- Rủi ro chấp nhận: các trang khác dưới `minhng3087.github.io` cùng origin nên đọc được token. Gist secret vẫn xem được nếu ai đó có link.

## 8. Cấu trúc code

| File | Trách nhiệm |
|---|---|
| `scripts/template/js/10_notes_core.js` | Định danh, gộp, định dạng file gist, hiển thị Markdown an toàn |
| `scripts/template/js/11_notes_store.js` | Ghi chú trên máy |
| `scripts/template/js/12_notes_gist.js` | Client Gist và phân loại lỗi |
| `scripts/template/js/13_notes_sync.js` | Tải, gộp, gửi, trạng thái |
| `scripts/template/js/14_notes_ui.js` | Giao diện và thời điểm đồng bộ |
| `scripts/template/js/20_main.js` | Đổi tên từ `10_main.js` để vẫn được nạp sau cùng; sửa phím ← → |
| `scripts/template/css/06_notes.css` | Kiểu dáng, dùng lại biến màu hiện có, kể cả chế độ tối |
| `tests/notes.test.js` | Test bằng `node --test tests/notes.test.js`, không cần cài thêm thư viện |

`build_index.py` đã tự ghép mọi file trong `template/` nên không đổi. `package_zip.py` và quy trình deploy không đổi. README thêm phần hướng dẫn tạo token và dùng ghi chú.

## 9. Kiểm thử

Tự động:
- Định danh: chèn mục, tiêu đề trùng, `###` đứng trước `##`, đổi tên tiêu đề.
- Từng dòng của bảng gộp; hai máy hội tụ về cùng nội dung sau khi gộp.
- Client với API giả lập: tạo gist, tìm gist nhiều trang kết quả, từng loại lỗi, gõ tiếp trong lúc gửi, file hỏng không bị ghi đè.
- Hiển thị: HTML thô, link `javascript:` và khối `mermaid`.

Trên trình duyệt, cỡ PC và điện thoại: thêm, sửa, xóa, tải lại trang; phím ← →; đánh dấu mục lục; ghi chú mất mục gốc; hộp thoại đồng bộ; bản in; chế độ sáng và tối; số thứ tự và link mục không đổi.

Đồng bộ thật giữa hai thiết bị do chủ repo tự thử bằng token của mình.

## 10. Tiêu chí hoàn thành

1. Ghi chú viết trên một thiết bị hiện trên thiết bị kia sau khi mở lại tab.
2. Mất mạng hoặc hỏng token không làm mất ghi chú trên máy.
3. Chèn một mục mới vào trang không làm ghi chú của mục khác bị lệch.
4. Không có token, web hoạt động như cũ và ghi chú vẫn dùng được trên một máy.
