# File mẫu định dạng (chỉ để tham khảo format)

Nội dung bên dưới chỉ minh họa **hình thức** một file đầu ra: heading, dòng 参照ページ, sơ đồ Mermaid có `classDef`, bảng, gạch đầu dòng, 【要確認】. Đây không phải nội dung slide thật: không chép bất kỳ ý, tên dịch vụ hay số trang nào từ đây vào file đầu ra. Mọi nội dung thật phải lấy từ slide PDF.

Ví dụ file `03_guardrails_for_amazon_bedrock.md`, trong đó "入力フィルタリングの流れ" là đầu mục con trong danh sách đầu mục:

````markdown
# Guardrails for Amazon Bedrock

## 概要
> 参照ページ: p.41

- **Guardrails** は生成AIアプリケーションの入力と出力に**ポリシー**を適用する機能
- 有害コンテンツ・**PII（個人を特定できる情報）**・禁止トピックを制御できる

## 入力フィルタリングの流れ
> 参照ページ: p.42–43

```mermaid
flowchart LR
    U["ユーザー"] --> IF["AWS Lambda<br/>Input Filter"]
    IF --> C["Amazon Comprehend<br/>PII検出"]
    IF --> R["RegEx"]
    subgraph EP["Inference Endpoint"]
        B["Amazon Bedrock"]
        S["Amazon SageMaker"]
    end
    C --> EP
    R --> EP
    class U io
    class IF compute
    class C,B,S ml
    classDef compute fill:#ED7100,stroke:#9a4a00,color:#fff
    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
    classDef io fill:#4a86c8,stroke:#1f4e79,color:#fff
```

## フィルターの種類
> 参照ページ: p.44

| フィルター | 対象 | 主な設定 |
|---|---|---|
| **Content filters** | 有害カテゴリ | 強度（Low / Medium / High） |
| **Denied topics** | 禁止トピック | トピックの定義と例 |
| **Sensitive information filters** | PII | ブロック または マスク |

- 注意: 入力と出力の両方に適用できる
- しきい値の既定値は【要確認 p.44】
````

Những điểm cần để ý trong mẫu:
- Heading tiếng Nhật, tên dịch vụ/tính năng AWS giữ tiếng Anh.
- Mỗi heading có ngay dòng `> 参照ページ:`.
- Node dịch vụ ghi "tên dịch vụ + vai trò"; mỗi dịch vụ 1 node; khối nhiều dịch vụ dùng `subgraph`; RegEx (không phải dịch vụ AWS) không tô màu.
- Chỉ dán những `classDef` mà sơ đồ dùng.
- Không có emoji; dùng `注意:` thay cho icon.
- Sơ đồ Mermaid có dịch vụ AWS trong mẫu chỉ minh họa cú pháp, dành cho trường hợp tự dựng từ chữ trong slide (khi đó phải ghi dòng `※ スライドの文章から作成した図（スライドに図はありません）`). Nếu slide có sẵn sơ đồ kiến trúc chứa dịch vụ AWS thì chèn ảnh gốc, ví dụ `![入力フィルタリングの構成（スライド p.42）](images/03_p42_input_filtering.png)`, không thêm dòng mô tả lại nội dung ảnh.
