# Amazon Bedrock Cross-Region Inference

> 参照ページ: p.304–305

## Cross-Region Inference の概要

> 参照ページ: p.304

- 頻出テーマ：**多くの機能で必須**、または強く推奨されている
- **サービス中断時**に、ワークロードを**複数の AWS リージョンに分散**する
  - 特定リージョンでの**クォータ制限**や**ピーク使用**による制約時にも
- **Organizations の SCP（service control policies）**がリージョンをブロックし、動作しなくなることがある
  - 有効化する**すべてのリージョンを SCP で許可**するか、**リージョンを指定しない**ようにする
- **Inference profiles**
  - **Specific geography**：自分の地域（geography）内で最適なリージョンを選択
  - **Global**：最適な商用 AWS リージョンを選択
  - **Provisioned Throughput では使えない**

## Geographic と Global の比較

> 参照ページ: p.305

```mermaid
flowchart TB
    CRI["Cross-Region Inference"] --> G["Geographic cross-region inference"]
    CRI --> GL["Global cross-region inference"]
    G --> G1["データレジデンシー要件がある場合に有用<br/>標準価格"]
    GL --> GL1["スループット最大化<br/>10% のコスト削減"]
```

※ スライドの文章から作成した図（スライドに図はありません）

| 項目 | Geographic cross-region inference | Global cross-region inference |
|---|---|---|
| 用途 | **データレジデンシー要件**がある場合に有用 | **スループットの最大化** |
| 価格 | **標準価格** | **10% のコスト削減** |

- 価格は**呼び出し元のリージョン**に基づく
- これらのリージョンを**アカウントで有効化する必要はない**
- データは**転送中に暗号化**され、**CloudTrail** に記録される
