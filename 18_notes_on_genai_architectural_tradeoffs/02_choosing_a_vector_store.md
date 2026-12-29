# ベクトルストアの選び方（Choosing a Vector Store）

> 参照ページ: p.657–660

## 選択肢の比較

> 参照ページ: p.657

| Lựa chọn | Phù hợp nhất với | Lý do chọn | Chi phí | Công vận hành | Bảo mật và tuân thủ | Hạn chế / lưu ý chính |
|---|---|---|---|---|---|---|
| **OpenSearch Service (managed cluster)** | **Custom RAG** quy mô lớn, khi **muốn tự kiểm soát** | Tính năng tìm kiếm trưởng thành. **Kiểm soát mạnh** việc tinh chỉnh hiệu năng, cấu hình index và mạng | \$\$–\$\$\$ (**chạy liên tục**) | Trung bình (Medium) | Các mô hình dùng VPC, **kiểm soát truy cập chi tiết** (tùy cấu hình) | **Trả tiền theo dung lượng đã cấp phát**. Việc tinh chỉnh rất quan trọng |
| **OpenSearch Serverless** | **Lưu lượng truy vấn tăng vọt / biến động**, **muốn ít phải vận hành** | **Không phải quản lý cluster**. Lựa chọn mặc định tốt cho "**serverless RAG**" | \$–\$\$ (**theo mức sử dụng**) | Thấp (Low) | Các mô hình **xoay quanh IAM**. Ít tùy chọn cấu hình hơn bản provisioned | **Ít quyền tinh chỉnh hơn**. Độ ổn định của hiệu năng có thể thay đổi |
| **Amazon Kendra** | **Tìm kiếm tài liệu doanh nghiệp có phân quyền** | Được xây dựng cho nội dung doanh nghiệp, áp dụng **ACL ở cấp tài liệu** (lợi thế rất lớn nếu dùng **SharePoint / Confluence / Box**) | \$\$\$ | Rất thấp (Very low) | **Bảo mật mạnh ở cấp doanh nghiệp** | Ít "tinh chỉnh kiểu vector DB". **Chi phí có thể cao** khi triển khai ở doanh nghiệp lớn |
| **Aurora PostgreSQL + pgvector** | "**RAG + dữ liệu quan hệ**" trong cùng một hệ thống | Đã có sẵn dữ liệu quan hệ + bộ lọc metadata + **transaction**. Thêm tìm kiếm tương đồng vector ngay trong **cùng DB** | \$\$ (tùy kích thước / HA) | Trung bình (Medium) | Tuân thủ tốt + quản trị DB. Theo AWS, chạy được trên **GovCloud** | Cần **bật pgvector** và **đúng phiên bản**. **Mở rộng và tinh chỉnh ANN là việc của bạn** |
| **Neptune Analytics** | "**RAG + quan hệ dạng đồ thị**" và suy luận lai (hybrid reasoning) | Tốt nhất khi **các mối quan hệ là quan trọng** (**nhóm gian lận (fraud rings)**, chuỗi cung ứng, đồ thị IAM) + tìm kiếm vector ngay trong lúc duyệt đồ thị | \$\$–\$\$\$ | Trung bình (Medium) | Phù hợp với **các ngành chịu quản lý chặt**. Các mô hình quản trị đồ thị | Là **engine phân tích**. **Việc nạp vector có ràng buộc** (ví dụ: không nạp được từ snapshot của Neptune DB) |
| **Amazon S3 Vectors** | Lưu trữ vector **quy mô cực lớn**, **tối ưu chi phí** (đặc biệt với dữ liệu trên S3) | **Kho vector chuyên dụng** trong S3. Được giới thiệu là giảm mạnh chi phí + vận hành đơn giản "**không cần hạ tầng**", nhưng **độ trễ có thể cao** | \$ (rất chú trọng chi phí) | Rất thấp (Very low) | Kế thừa **mô hình độ bền / tính sẵn sàng** của S3. Các mô hình truy cập dựa trên IAM | **Giới hạn về metadata / lọc** (ví dụ: giới hạn metadata trên mỗi vector khi dùng với Bedrock KB). **Có thể rất chậm** |

## 問題文のキーワードから選ぶ

> 参照ページ: p.658

| Đề bài nhắc đến | Chọn |
|---|---|
| SharePoint / Confluence / quyền truy cập tài liệu / "**phải tuân theo ACL hiện có** (must respect existing ACLs)" | **Kendra** |
| **Quan hệ dạng đồ thị** ("ai quen ai", nhóm gian lận, lineage, đồ thị phụ thuộc) | **Neptune Analytics** |
| Đã dùng **Postgres** + cần **join / transaction** + tìm kiếm vector | **Aurora + pgvector** |
| **Kho vector khổng lồ** + áp lực chi phí + phần lớn vector gắn với **object trên S3** | **S3 Vectors** |
| Cần **nền tảng tìm kiếm đầy đủ** + **nhiều quyền tinh chỉnh** | **OpenSearch managed** |
| **Lưu lượng khó đoán** + "**giảm tối đa việc vận hành** (minimize ops)" | **OpenSearch Serverless** |

## 最優先事項から選ぶ

> 参照ページ: p.659

```mermaid
flowchart LR
    Q["何を最優先するか"]
    Q -->|"Cost-first<br/>（コスト優先）"| S3V["Amazon S3 Vectors<br/>（巨大なコーパス、低頻度のクエリ）"]
    Q -->|"Permissions-first<br/>（権限優先）"| K["Amazon Kendra"]
    Q -->|"Relationship-first<br/>（関係性優先）"| N["Neptune Analytics"]
    Q -->|"SQL-first<br/>（SQL 優先）"| A["Aurora + pgvector"]
    Q -->|"Search-first<br/>（検索優先）"| O["OpenSearch<br/>（managed / serverless）"]
    class S3V storage
    class K ml
    class N,A,O db
    classDef storage fill:#3F8624,stroke:#2a5a18,color:#fff
    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
    classDef db fill:#C925D1,stroke:#7d1782,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

## OpenSearch と OpenSearch Serverless の比較

> 参照ページ: p.660

| 観点 | OpenSearch | OpenSearch Serverless |
|---|---|---|
| **課金** | **常時稼働のノード** | **リクエスト単位 + ストレージ** |
| **チューニング** | **完全に制御できる**（shards） | 限定的 |
| **レイテンシー** | **予測可能** | 変動する |
| **スケーリング** | 手動 / 自動 | **自動** |
| **試験での傾向（Exam Bias）** | 「**きめ細かな制御が必要**（Need fine-grained control）」 | 「**予測できないトラフィック**（Unpredictable traffic）」 |
