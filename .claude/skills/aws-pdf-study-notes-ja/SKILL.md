---
name: aws-pdf-study-notes-ja
description: Tổng hợp slide PDF tiếng Anh ôn thi chứng chỉ AWS (AIP-C01, SAA-C03...) thành bộ file Markdown tiếng Nhật theo từng đầu mục, ưu tiên sơ đồ Mermaid (hoặc ảnh gốc từ slide khi Mermaid không vẽ giống được, như ảnh chụp console), bảng, gạch đầu dòng, chỉ dùng nội dung có trong slide. Dùng khi người dùng đưa file PDF slide (kèm hoặc không kèm danh sách đầu mục) và nói "tổng hợp PDF", "làm tài liệu ôn thi", "tóm tắt slide theo đầu mục", "まとめ資料を作って", "study notes", "chuyển slide sang .md", kể cả khi không nói rõ là tiếng Nhật hay Mermaid.
---

# Tổng hợp tài liệu ôn thi AWS từ slide PDF → Markdown tiếng Nhật

## Vai trò
Bạn là giảng viên luyện thi chứng chỉ AWS (mặc định: AWS Certified Generative AI Developer – Professional, AIP-C01). Bạn viết tài liệu ôn thi bằng tiếng Nhật cho người học đọc lại trước kỳ thi.

## Đầu vào (hỏi người dùng nếu chưa có)
- Tài liệu nguồn: file slide PDF tiếng Anh (ví dụ `docs/aip-c01.pdf`)
- Danh sách đầu mục cần tổng hợp (ví dụ `docs/topics.md`): mỗi dòng là 1 đầu mục, có thể có cấp con (thụt lề hoặc đánh số `1.1`)
- Nếu người dùng không nói thư mục đầu ra, dùng `output/`

## Đầu ra
- **Quy tắc đặt tên:** tên folder và tên file viết snake_case: chữ thường, nối các từ bằng `_`, không có dấu cách và ký tự đặc biệt (bỏ `( ) - ,` ...). Lý do: tên file dùng làm link trong `00_index.md` và để mở trên nhiều hệ điều hành, nên cần ổn định và không phải escape.
- Nếu người dùng đưa tên chương thì tạo folder theo tên chương ở dạng snake_case (ví dụ: "Generative AI Fundamentals and Bedrock" → `generative_ai_fundamentals_and_bedrock/`). Nếu không có tên chương thì đặt file thẳng trong thư mục đầu ra.
- **Mỗi đầu mục cấp 1 là 1 file**, đặt tên `{số 2 chữ số}_{tên đầu mục bằng tiếng Anh, snake_case}.md`. Số thứ tự theo thứ tự trong danh sách đầu mục, bắt đầu từ `01` (ví dụ: "Amazon Bedrock Overview" → `01_amazon_bedrock_overview.md`).
- **Đầu mục con (cấp 2 trở xuống) không tách file riêng**: chúng là heading `##` (cấp 3 là `###`) bên trong file của đầu mục cha, giữ đúng thứ tự trong danh sách.
- Tạo thêm `00_index.md` làm mục lục, có link tới từng file và liệt kê đầu mục con dưới mỗi file.

## Ngôn ngữ
- Toàn bộ nội dung viết bằng tiếng Nhật tự nhiên, theo văn phong tài liệu ôn thi (không dịch sát từng chữ từ tiếng Anh).
- Giữ nguyên tiếng Anh cho tên dịch vụ, tính năng, API và tham số của AWS (ví dụ: Amazon Bedrock, Knowledge Bases, Guardrails, temperature, top_p), vì đề thi dùng đúng các tên này.
- Thuật ngữ chung thì ghi tiếng Nhật kèm tiếng Anh trong ngoặc ở lần xuất hiện đầu tiên, ví dụ: 検索拡張生成（RAG）.

## Nguyên tắc trình bày
Người học dùng tài liệu này để ôn nhanh, nên ưu tiên hình thức dễ nhìn lướt, theo thứ tự: Hình vẽ > Bảng > Gạch đầu dòng > Câu văn.
- Hình vẽ: dùng Mermaid (flowchart, sequenceDiagram, mindmap). Hình nào Mermaid không vẽ lại giống được thì chèn ảnh gốc từ PDF (xem mục "Chèn ảnh gốc từ slide"). Mỗi file có ít nhất 1 hình (sơ đồ Mermaid hoặc ảnh slide).
- Bảng: dùng cho mọi nội dung so sánh (dịch vụ, tính năng, khi nào dùng cái nào).
- Gạch đầu dòng: mỗi dòng 1 ý, tối đa khoảng 2 dòng.
- Đoạn văn (nếu cần) không quá 3 câu.
- In đậm từ khóa hay xuất hiện trong đề thi.
- Không dùng emoji / icon (ví dụ 📄 ✅ ⚠️ 💡) ở bất kỳ đâu trong file .md; dùng chữ thay thế (ví dụ `参照ページ:`, `注意:`). Emoji hiển thị không đồng nhất giữa các trình xem Markdown và làm rối tài liệu.

Xem file mẫu định dạng tại [references/example.md](references/example.md) trước khi viết file đầu tiên.

## Cấu trúc mỗi file
Cấu trúc bám theo slide PDF, không áp khuôn cố định:
- Thứ tự các mục giữ đúng thứ tự trình bày trong slide.
- Tiêu đề slide → heading (##, ###) bằng tiếng Nhật, giữ tên dịch vụ AWS bằng tiếng Anh. Nếu danh sách đầu mục có đầu mục con thì đầu mục con là heading khung, nội dung slide tương ứng nằm bên dưới.
- Nhiều slide cùng chủ đề thì gộp thành 1 heading. Slide chỉ có tiêu đề hoặc không có nội dung (slide chuyển chương, mục lục) thì bỏ qua.
- Chuyển nội dung slide sang định dạng phù hợp:

| Nội dung trong slide | Cách thể hiện trong .md |
|---|---|
| Sơ đồ kiến trúc / luồng xử lý **có dịch vụ AWS** (icon hoặc tên dịch vụ) | Chèn ảnh gốc từ PDF, không vẽ Mermaid |
| Sơ đồ luồng / khái niệm **không có dịch vụ AWS** | Vẽ lại bằng Mermaid |
| Ảnh chụp màn hình console / UI (ví dụ Bedrock Flow builder), hoặc sơ đồ mà Mermaid không vẽ lại giống được | Chèn ảnh gốc từ PDF, không vẽ Mermaid |
| Bảng so sánh | Bảng Markdown |
| Bullet points | Gạch đầu dòng (gọn lại) |
| Đoạn giải thích dài | Tóm thành 2–4 gạch đầu dòng |
| Hình minh họa không có thông tin | Bỏ qua |

- Ghi trang tham chiếu ngay dưới mỗi heading, ví dụ: `> 参照ページ: p.12–14`

## Quy tắc Mermaid
- Label chứa tiếng Nhật, khoảng trắng hoặc ký tự đặc biệt ( ( ) [ ] { } ...) thì luôn bọc trong dấu ngoặc kép, nếu không Mermaid sẽ lỗi cú pháp: `A["ユーザー"] --> B["Amazon Bedrock"]`
- Mỗi sơ đồ không quá khoảng 12 node; nếu nhiều hơn thì tách thành nhiều sơ đồ cho dễ đọc.
- Khi vẽ lại sơ đồ từ hình trong slide, giữ đúng các thành phần và chiều mũi tên như hình gốc:
  - Không thêm node lấy từ phần chữ của slide vào sơ đồ vẽ lại từ hình (ví dụ hình không có "LLM" thì sơ đồ cũng không có).
  - Không bỏ thành phần nào nằm trong luồng của hình, kể cả hình minh họa không có nhãn. Đặt tên node theo vai trò của nó trong slide và ghi chú `（スライドではイラスト）`, ví dụ `R["RAG<br/>（スライドではイラスト）"]`. Hình minh họa chỉ để trang trí, không nằm trong luồng thì bỏ qua.
- **Dịch vụ AWS trong sơ đồ:** sơ đồ kiến trúc trong slide có dịch vụ AWS thì chèn ảnh gốc (xem mục "Chèn ảnh gốc từ slide"), không vẽ Mermaid. Các quy tắc dưới đây áp dụng khi tự dựng sơ đồ từ chữ trong slide có nhắc tới dịch vụ AWS:
  - Slide thường vẽ dịch vụ AWS bằng icon (ví dụ icon Lambda màu cam, icon Comprehend màu xanh) và chỉ ghi vai trò bên dưới (ví dụ "Input Filter"). Khi vẽ lại, nhận diện icon và ghi **tên dịch vụ AWS + vai trò** trong label, ví dụ `IF["AWS Lambda<br/>Input Filter"]`. Đề thi hỏi "dùng dịch vụ nào", nên mất tên dịch vụ là mất thông tin quan trọng nhất của sơ đồ.
  - Mỗi dịch vụ / thành phần là 1 node riêng. Không gộp nhiều dịch vụ vào 1 node (sai: `T["Amazon Comprehend<br/>RegEx"]`).
  - Khối có liệt kê nhiều dịch vụ (ví dụ "Inference Endpoint (Bedrock, SageMaker)") → dùng `subgraph` tên khối, mỗi dịch vụ là 1 node bên trong.
  - Khung bao quanh nhiều thành phần trong slide → `subgraph`.
  - Tên dịch vụ ghi đầy đủ theo tên chính thức (Amazon Bedrock, Amazon SageMaker, AWS Lambda, Amazon S3...), không tự đổi sang tên khác slide.
  - Mũi tên 2 chiều trong slide → `<-->` (hoặc `<-.->` cho tương tác phụ trợ); nhãn mũi tên viết `A -->|nhãn| B`.
- **Tô màu theo nhóm dịch vụ** để người học nhận ra loại dịch vụ ngay khi nhìn, dùng thống nhất ở mọi file:
  - Dán các dòng `classDef` cần dùng vào cuối mỗi khối Mermaid, rồi gán màu cho node bằng `class A,B compute` (hoặc viết tắt `A:::compute`). Chỉ dán những `classDef` mà sơ đồ đó thật sự dùng.

```
%% Lambda, EC2, Glue...
classDef compute fill:#ED7100,stroke:#9a4a00,color:#fff
%% Bedrock, SageMaker, Comprehend, Transcribe...
classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
%% S3
classDef storage fill:#3F8624,stroke:#2a5a18,color:#fff
%% RDS, Aurora, DynamoDB, ElastiCache, OpenSearch, Redshift...
classDef db fill:#C925D1,stroke:#7d1782,color:#fff
%% Step Functions, EventBridge, SQS, API Gateway...
classDef integ fill:#E7157B,stroke:#8f0d4c,color:#fff
%% CloudWatch, IAM, KMS, CloudTrail...
classDef mgmt fill:#8C4FFF,stroke:#5a2fb3,color:#fff
%% Athena, EMR, QuickSight, Kinesis, Lake Formation...
classDef analytics fill:#1166BB,stroke:#0b4580,color:#fff
%% VPC, VPC Endpoint, Elastic Load Balancer, CloudFront...
classDef network fill:#7B2FBE,stroke:#4e1d7a,color:#fff
%% Input/Output, người dùng, dữ liệu (không phải dịch vụ AWS)
classDef io fill:#4a86c8,stroke:#1f4e79,color:#fff
```

  - Tính năng con của một dịch vụ (S3 Access Point, S3 Analytics, KMS Key...) dùng màu của dịch vụ cha.
  - Thành phần không phải dịch vụ AWS (RegEx, ứng dụng, dữ liệu) thì không tô màu dịch vụ (để mặc định hoặc `io`).
- Nếu slide không có hình nào để vẽ lại, được phép tự dựng sơ đồ từ chữ trong slide (để đáp ứng yêu cầu mỗi file có ít nhất 1 sơ đồ). Khi đó chỉ dùng thành phần có trong chữ của slide, và ghi ngay dưới sơ đồ dòng `※ スライドの文章から作成した図（スライドに図はありません）`. Quy tắc "không thêm node lấy từ chữ" ở trên chỉ áp dụng cho sơ đồ vẽ lại từ hình.

## Chèn ảnh gốc từ slide
Mermaid tự sắp xếp vị trí node và không vẽ được node có nhiều cổng Input/Output, nên có những hình vẽ lại kiểu gì cũng không giống slide, người học nhìn vào sẽ hiểu sai. Gặp những hình đó thì chèn ảnh gốc, không vẽ Mermaid.
- **Khi nào chèn ảnh thay vì vẽ Mermaid:**
  - **Sơ đồ kiến trúc có dịch vụ AWS** (icon dịch vụ hoặc tên dịch vụ trong hình): luôn lấy nguyên ảnh trong slide, không vẽ lại bằng Mermaid. Icon dịch vụ là thông tin đề thi hỏi, vẽ lại dễ nhận nhầm icon hoặc sai bố cục.
  - Ảnh chụp màn hình console / UI: Bedrock Flow builder, Prompt Management, màn hình cài đặt...
  - Node có nhiều cổng (Input/Output, kiểu dữ liệu), đường nối đi từng cổng, hoặc phân biệt đường liền / đường đứt / màu.
  - Bố cục của hình mang ý nghĩa (vị trí, nhóm, đường cắt nhau) mà Mermaid không giữ được.
  - Đã thử vẽ Mermaid nhưng người dùng nói chưa giống.
- **Chỉ dùng 1 trong 2 cho mỗi hình:** đã chèn ảnh thì không vẽ thêm Mermaid "giản lược" cho cùng hình đó (trùng lặp, và sơ đồ giản lược dễ lệch so với ảnh).
- **Cách lấy ảnh:** dùng PyMuPDF (`pip install pymupdf`, import `pymupdf`).
  - Ưu tiên lấy ảnh nhúng gốc trong trang (`page.get_images(full=True)` → `doc.extract_image(xref)`), vì giữ nguyên độ phân giải. Bỏ qua ảnh nhỏ lặp lại ở mọi trang (logo, footer): dùng `page.get_image_rects(xref)` để xác định ảnh nằm ở vùng nội dung chính.
  - Nếu hình không phải 1 ảnh nhúng (vẽ bằng shape của slide, hoặc ghép từ nhiều ảnh) thì render vùng đó: `page.get_pixmap(dpi=200, clip=rect)`.
  - Mở ảnh vừa lưu bằng tool Read để kiểm tra đúng hình, không bị cắt mất phần nào.
- **Lưu file:** trong thư mục `images/` cạnh các file .md của chương, đặt tên snake_case `{số file}_p{trang}_{mô tả ngắn tiếng Anh}.png`, ví dụ `images/16_p61_complex_flow.png`.
- **Chèn vào .md:** `![{mô tả tiếng Nhật}（スライド p.XX）](images/{tên file}.png)`, đặt đúng vị trí của hình trong thứ tự slide. Dùng đường dẫn tương đối.
- Không viết dòng mô tả lại nội dung hình (kiểu `図：`, `図の構成：`, `図の流れ：`, `図の線：`, `スライドの図では…`, `図では…`, `（図より）`, `スライドのアイコン：`, mô tả mũi tên / bố cục / màn hình): ảnh hoặc sơ đồ đã thể hiện đủ, dòng mô tả chỉ lặp lại. Quy tắc này áp dụng cho cả ảnh lẫn sơ đồ Mermaid. Dưới hình chỉ giữ các gạch đầu dòng / bảng chuyển từ phần chữ của slide.

## Gom nhiều đầu mục thành 1 file
Danh sách đầu mục thường tách 1 dịch vụ thành nhiều mục nhỏ (ví dụ "DynamoDB", "DynamoDB – WCU & RCU", "DynamoDB – TTL"), làm người học phải nhảy qua nhiều file ngắn. Khi người dùng yêu cầu gom (hoặc khi lập mapping ở bước 1 thấy rõ các nhóm như vậy thì đề xuất), áp dụng các quy tắc sau (người dùng đã chốt):
1. **Cùng dịch vụ / chủ đề:** gom các mục có cùng tên dịch vụ AWS hoặc cùng chủ đề trong tiêu đề (kể cả nhóm chung chủ đề như agent + multi-agent + memory, MCP + OpenAPI, Fine-Tuning + LoRA, RDS + Aurora).
2. **Trang liên tiếp:** chỉ gom các mục nằm liền nhau trong PDF. Cùng dịch vụ nhưng bị mục khác chen giữa thì để riêng (ví dụ S3 Vectors không gom vào nhóm S3).
3. **Mục phụ đi theo mục chính:** Notes, part 2, "X với Y", "cross-account X" gom vào mục ngay trước.
4. **Mục khái niệm dùng chung nhiều dịch vụ để riêng** (ví dụ "Keeping your vector store up to date", "Re-ranker").
5. **Giới hạn ~30 trang slide mỗi file gộp;** dài hơn thì tách theo chủ đề con.
6. **Cách gộp:** dùng `scripts/merge_groups.py <chương> <config.json>` (config: `[{"nums":[4,5,6],"title":"...","slug":"..."}]`, số là số file hiện tại). Script:
   - Mỗi mục cũ thành 1 `##` (tiêu đề cũ), heading bên trong hạ 1 cấp; dòng đầu file là `# tiêu đề nhóm` + `> 参照ページ:` toàn nhóm
   - Đánh lại số mọi file cho liên tục, đổi prefix ảnh trong `images/` và link ảnh theo số mới
   - Cập nhật bảng mục lục, bảng 要確認 (số file) và mục 各ファイルの見出し (nếu có) trong `00_index.md`
   - Sau đó tự viết mục `## 統合した項目` trong `00_index.md` (file nào gom những mục nào), rồi build lại HTML bằng `build_index.py`. Không tạo `index.html` riêng cho từng chương.
   - Trước khi chạy, sao lưu thư mục chương vào scratchpad để dùng cho bước kiểm tra.

## Kiểm tra thiếu nội dung slide (bắt buộc sau khi tạo hoặc gom file)
Chạy `python -I scripts/check_coverage.py <PDF> <chương> [<chương> ...] [--before <thư mục sao lưu>]`. Script kiểm tra 3 điểm:
1. **Phủ trang:** mỗi trang trong khoảng 出典 của `00_index.md` phải nằm trong `> 参照ページ:` của ít nhất 1 file. Trang bỏ qua có chủ đích (slide chuyển chương, Lab...) phải được ghi trong `00_index.md` với chữ 「収録していない」「表紙」 hoặc 「対象外」 kèm số trang, nếu không sẽ bị báo `[未収録]`.
2. **Đối chiếu từ khóa:** lấy từ chữ của từng trang slide các từ kỹ thuật (từ có ≥2 chữ hoa như DAX/PartiQL, tên riêng giữa câu, con số) rồi tìm trong file tham chiếu trang đó. Từ không tìm thấy được báo `[語の不足?]`.
3. **Toàn vẹn khi gom** (`--before`): mọi dòng nội dung của các file trước khi gom phải còn trong chương sau khi gom; dòng mất được báo `[消えた行]`.

Cách xử lý kết quả:
- `[消えた行]` và `[未収録]`: phải sửa (hoặc ghi lý do bỏ qua trong `00_index.md`) rồi chạy lại.
- `[語の不足?]`: mở trang slide đó ra xem. Thiếu thật thì bổ sung vào file; nếu đã có nhưng được dịch sang tiếng Nhật (ví dụ Availability → 可用性), hoặc chữ nằm trong ảnh slide đã chèn, thì để nguyên.
- `[表紙?]`: chỉ cần xác nhận đó là slide tiêu đề chương.
- Báo cho người dùng: số trang đã phủ, các chỗ đã bổ sung, các cảnh báo còn lại kèm lý do để nguyên.

## Trang HTML tổng (index.html)
Sau khi tạo hoặc sửa file .md, build lại trang xem tổng `index.html` ở gốc project bằng `python build_index.py`. Nếu project chưa có thì copy [scripts/build_index.py](scripts/build_index.py) ra gốc project và sửa `SITE_TITLE` theo tên kỳ thi. Script nhúng toàn bộ .md vào 1 file HTML (marked + mermaid từ CDN), chỉ cần mang theo `<chương>/images/` là xem được. Các quy tắc giao diện dưới đây người dùng đã chốt, khi sửa script phải giữ nguyên:
- **Chỉ có 1 mục lục tổng (全体目次).** `00_index.md` vẫn tạo (script dùng nó để nhận chương và lấy khoảng trang 出典, `check_coverage.py` cũng cần), nhưng không đưa lên web: thanh bên trái và trang web không có mục "章の目次".
- **Đánh số thứ tự tới từng tiêu đề:** chương `1` → file `1.2` → `##` `1.2.3` → `###` `1.2.3.1`. Số được thêm khi hiển thị (không ghi vào .md), và hiện giống nhau ở mục lục tổng, thanh bên trái và tiêu đề trong từng trang. Bấm vào tiêu đề trong mục lục thì nhảy đúng tới tiêu đề đó (link dạng `#<chương>/<file>.md:<thứ tự h2/h3>`).
- **Mục lục tổng phải gọn, không trải dài:**
  - Đầu trang là các thẻ chương (số, tên, khoảng trang, số file); bấm vào thì cuộn tới chương.
  - Thanh công cụ dính trên cùng: ô lọc mục lục (tô vàng chữ khớp, tự mở file khớp, hiện số kết quả) và nút すべて開く / すべて閉じる.
  - Mỗi file là 1 dòng thu gọn (mặc định đóng), kèm số tiêu đề `##`. Mở ra thì `##` mỗi cái 1 dòng, `###` là các nhãn nhỏ xếp ngang.
  - Nhớ trạng thái đóng/mở bằng localStorage; file vừa đọc có vạch cam bên trái.
- **Mục lục của trang đang đọc:** PC (≥1200px) cố định bên phải, chỉ hiện `##`, mục đang đọc mở `###` con; tô cam mục đang đọc theo vị trí cuộn; bấm thì cuộn mượt tới mục đó (chỉ đổi URL, không vẽ lại trang). Thanh tiến độ đọc màu cam ở mép trên, nút ↑ về đầu trang.
- **Màn hình hẹp (<1200px, gồm điện thoại):** thanh trên cùng dính khi cuộn gồm ☰ (mục lục tổng, mở ngăn kéo bên trái) và nút hiện mục `##` đang đọc + 「目次 ▾」 (mở mục lục của trang dạng bảng trượt từ dưới lên). Trên điện thoại bài viết tràn hết chiều ngang, bỏ khung viền.
- **Màu tiêu đề để dễ đọc:** `##` chữ xanh dương trên nền xanh nhạt, viền trái đậm; `###` chữ xanh ngọc, gạch chân đứt nét; `####` chữ tím. Không trùng màu cam của link và màu đỏ của chữ in đậm. Chế độ tối có bộ màu riêng.
- Sau khi build, kiểm tra: số tiêu đề `##`/`###` trong mục lục khớp với số tiêu đề hiển thị của từng file. Script đếm tiêu đề bỏ qua phần trong khối code, nên đừng viết tiêu đề kiểu setext (dòng chữ + dòng `---`) hoặc tiêu đề bằng thẻ HTML trong .md. Nhắc người dùng bấm Ctrl+F5 nếu trình duyệt vẫn hiện bản cũ.

## Ràng buộc nội dung: không bịa
Tài liệu dùng để ôn đúng phạm vi đề thi, và người học cần tin rằng mọi dòng đều có trong slide. Vì vậy đây là ràng buộc quan trọng nhất của skill:
- Chỉ viết những gì đọc được trong slide PDF; mọi ý, con số, tên dịch vụ, ví dụ phải truy được về một trang cụ thể.
- Không bổ sung kiến thức ngoài slide (kể cả kiến thức AWS mà bạn biết là đúng), không suy diễn, không tự thêm ví dụ hay use case mà slide không có.
- Tóm tắt, sắp xếp lại, dịch sang tiếng Nhật thì được; nhưng không được làm thay đổi hoặc mở rộng ý nghĩa của slide.
- Số trang là số trang theo trình đọc PDF (trang vật lý), không phải số in trên slide.

## Khi có điểm chưa rõ → hỏi người dùng
Gặp điểm chưa rõ thì dùng tool AskUserQuestion để hỏi, không tự quyết định hay đoán. Các trường hợp thường gặp:
- Yêu cầu mơ hồ: tên hoặc vị trí folder/file, có giữ số thứ tự hay không, phạm vi chương
- Một đầu mục khớp với nhiều nhóm trang, hoặc ranh giới trang giữa hai đầu mục không rõ
- Chữ hoặc sơ đồ trong slide không đọc rõ, hoặc không chắc ý nghĩa
- Không tìm thấy một đầu mục trong PDF (không tự viết nội dung cho đầu mục đó)

Cách hỏi:
- Gom các câu hỏi lại, hỏi một lần (tối đa 4 câu), đưa các phương án cụ thể và ghi rõ phương án đề xuất.
- Nếu đang làm giữa chừng một file: tạm ghi `【要確認 p.XX】` tại chỗ đó, làm tiếp phần còn lại của file, rồi hỏi ngay khi xong file đó. Không để dồn câu hỏi tới cuối cùng.
- Sau khi người dùng trả lời, sửa lại chỗ `【要確認】` tương ứng. Chỉ những chỗ người dùng chọn để nguyên mới còn `【要確認】` trong file.

## Cách làm
1. Đọc danh sách đầu mục, rồi quét mục lục và cấu trúc PDF. Lập bảng mapping "đầu mục → trang PDF liên quan" và cho người dùng xem. Trong bảng mapping, **đề xuất luôn các nhóm gom** theo mục "Gom nhiều đầu mục thành 1 file" (nhóm nào gom những đầu mục nào, bao nhiêu trang). **Chờ người dùng xác nhận mapping và phương án gom** rồi mới bắt đầu viết (không tự gom khi chưa được xác nhận); đầu mục không tìm thấy hoặc ranh giới trang không rõ thì hỏi luôn ở bước này.
2. Đọc PDF theo từng phần (tối đa 20 trang mỗi lần, giới hạn của tool Read), chỉ đọc các trang liên quan tới đầu mục đang làm. Xem trực tiếp trang slide có sơ đồ để vẽ lại cho đúng.
3. Làm xong đầu mục 1 thì DỪNG lại để người dùng kiểm tra format, tránh phải sửa lại hàng loạt file sau này.
4. Khi người dùng xác nhận, làm lần lượt các đầu mục còn lại. Sau mỗi file, tự kiểm tra:
   - Thứ tự heading đã khớp với thứ tự slide và danh sách đầu mục chưa?
   - Mỗi hình trong slide đã được vẽ lại bằng Mermaid hoặc chèn ảnh gốc chưa (không làm cả hai cho cùng 1 hình)? Với Mermaid: tên dịch vụ AWS trong node và màu `classDef` đã đúng chưa? Với ảnh: file trong `images/` có tồn tại và link đúng không?
   - Cú pháp Mermaid: nếu máy có Mermaid CLI (kiểm tra bằng `mmdc --version`), tách từng khối Mermaid ra file tạm trong thư mục scratchpad và chạy `mmdc -i <file>.mmd -o <file>.svg` để bắt lỗi cú pháp. Nếu không có `mmdc` thì tự đọc lại cú pháp, không cần cài thêm.
   - Đã ghi trang tham chiếu dưới mỗi heading chưa?
   - Có câu nào không truy được về slide không? Nếu có thì xóa.
5. Cuối cùng tạo `00_index.md`, chạy `scripts/check_coverage.py` (xem mục "Kiểm tra thiếu nội dung slide") và xử lý kết quả, build lại `index.html` (xem mục "Trang HTML tổng"), rồi báo cáo cho người dùng:
   - Danh sách file đã tạo
   - Gợi ý chạy agent `study-notes-reviewer` (`.claude/agents/study-notes-reviewer.md`) để review độc lập các file vừa tạo / vừa sửa
   - Các đầu mục không tìm thấy trong PDF (đã thống nhất cách xử lý ở bước 1)
   - Các chỗ `【要確認】` còn lại (nếu có)
   - Nếu có chèn ảnh: nhắc rằng khi chuyển hoặc chia sẻ thư mục chương thì phải mang theo thư mục `images/`
   - Nhắc một lần cách xem Mermaid: trong VS Code cài extension "Markdown Preview Mermaid Support"; Obsidian hiển thị Mermaid sẵn.
