# Amazon Bedrock Cross-Region Inference

> 参照ページ: p.304–305

## Cross-Region Inference の概要

> 参照ページ: p.304

```mermaid
flowchart TB
    P["Inference profiles"] --> G["Specific geography"]
    P --> L["Global"]
    G --> GR["自分の地域内の最適なリージョン"]
    L --> LR["最適な商用 AWS リージョン"]
```

※ スライドの文章から作成した図（スライドに図はありません）

| 観点 | 内容 |
|---|---|
| **位置づけ** | 頻出テーマ：**多くの機能で必須**、または強く推奨されている |
| **役割** | **サービス中断時**、または特定リージョンでの**クォータ制限・ピーク使用**による制約時に、ワークロードを**複数の AWS リージョンに分散**する |
| **注意: リージョンのブロック** | **Organizations の SCP（service control policies）**などがリージョンをブロックし、動作しなくなることがある |
| **ブロックへの対策** | 有効化する**すべてのリージョンを SCP で許可**するか、**リージョンを指定しない**ようにする |
| **Inference profiles の制約** | **Provisioned Throughput では使えない** |

## Geographic と Global の比較

> 参照ページ: p.305

| 項目 | Geographic cross-region inference | Global cross-region inference |
|---|---|---|
| **用途 / 特徴** | **データレジデンシー要件**がある場合に有用 | **スループットが最大化**される |
| **価格** | **標準価格** | **10% のコスト削減** |

- 価格は**呼び出し元のリージョン**に基づく
- これらのリージョンを**アカウントで有効化する必要はない**
- データは**転送中に暗号化**され、**CloudTrail** に記録される
