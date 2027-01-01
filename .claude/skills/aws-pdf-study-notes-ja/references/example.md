# Format sample (for format reference only)

The content below only illustrates the **form** of an output file: headings, the 参照ページ line, a Mermaid diagram with `classDef`, tables, bullets, 【要確認】. It is not real slide content: do not copy any point, service name or page number from here into an output file. All real content must come from the slide PDF.

Example file `03_guardrails_for_amazon_bedrock.md`, where "入力フィルタリングの流れ" is a subtopic in the topic list:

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

Points to note in the sample:
- Headings are in Japanese; AWS service/feature names stay in English.
- Each heading is followed immediately by a `> 参照ページ:` line.
- Service nodes say "service name + role"; 1 node per service; a block with several services uses `subgraph`; RegEx (not an AWS service) is not colored.
- Only the `classDef` lines the diagram uses are pasted.
- No emoji; `注意:` is used instead of an icon.
- The Mermaid diagram with AWS services in the sample only illustrates the syntax, for the case where you build a diagram from slide text (which then requires the line `※ スライドの文章から作成した図（スライドに図はありません）`). If the slides already have an architecture diagram with AWS services, insert the original image, e.g. `![入力フィルタリングの構成（スライド p.42）](images/03_p42_input_filtering.png)`, without a line describing the image's content.
