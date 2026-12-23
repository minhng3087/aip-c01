# Amazon Bedrock Guardrails

> 参照ページ: p.54–57

## Amazon Bedrock Guardrails

> 参照ページ: p.54

### Guardrails の機能

> 参照ページ: p.54

```mermaid
flowchart LR
    P["プロンプト"] --> G1["Amazon Bedrock Guardrails"]
    G1 --> M["テキスト基盤モデル"]
    M --> G2["Amazon Bedrock Guardrails"]
    G2 --> R["レスポンス<br/>または blocked message"]

    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
    classDef io fill:#4a86c8,stroke:#1f4e79,color:#fff
    class G1,G2 ml
    class P,R io
```

※ スライドの文章から作成した図（スライドに図はありません）

- **プロンプトとレスポンスの両方**に対するコンテンツフィルタリング
- **テキスト基盤モデル**で動作する

| 機能                             | 内容                                                                                               |
| ------------------------------ | ------------------------------------------------------------------------------------------------ |
| **Word filtering**             | 単語のフィルタリング                                                                                       |
| **Topic filtering**            | トピックのフィルタリング                                                                                     |
| **Profanities**                | 冒涜的な表現（不適切語）                                                                                     |
| **PII removal (or masking)**   | **個人を特定できる情報（PII）の削除またはマスキング**                                                                   |
| **Contextual Grounding Check** | **ハルシネーション防止**に役立つ。「**grounding**」（受け取ったコンテキストデータとレスポンスの類似度）と、**relevance**（クエリに対するレスポンスの関連性）を測定 |

- **エージェント**や **Knowledge Bases** に組み込める
- 「**blocked message**」（ブロック時のレスポンス）を設定できる

## Bedrock Guardrails：Automated Reasoning Checks

> 参照ページ: p.55

### Automated Reasoning Checks とは

> 参照ページ: p.55

- **複雑なポリシーの適用**に有用（住宅ローンの審査、医療情報など）
- **複雑なシナリオでのハルシネーション検出**に役立つ
- ポリシーを**明確で整理されたポリシー文書**（PDF）として提供する
  - **CreateAutomatedReasoningPolicy** API を使う
- Bedrock がポリシーを、適用可能な**構造化されたルールとロジック**に分解しようとする
- **シンプルに始めて、徐々に複雑にしていく**

### 例：育児休暇の適格性

> 参照ページ: p.55

- ポリシー文：「勤続 1 年以上のフルタイム従業員は育児休暇の対象となる（Full-time employees who have worked for at least 1 year are eligible for parental leave）」

```mermaid
flowchart TB
    A{"IsFullTime?"} -->|"Y"| B{"YearsOfService >= 1?"}
    A -->|"N"| F["EligibleForParentalLeave = false"]
    B -->|"N"| F
    B -->|"Y"| T["EligibleForParentalLeave = true"]
```

## トークンレベルの秘匿化（Token-Level Redaction）

> 参照ページ: p.57

### Token-Level Redaction とは

> 参照ページ: p.57

![Token-Level Redaction の構成：Input → AWS Lambda（Input Filter）→ Inference Endpoint（Bedrock, SageMaker）→ Output → AWS Lambda（Output Filter）→ Nice and clean response（スライド p.57）](images/05_p57_token_level_redaction.png)

- **Guardrails だけでは不十分**な場合がある
- システムの周囲に **Token-Level Redaction** を構築して、次を行う：
  - リクエストが**モデルに届く前に**機密トークンをフィルタリング
  - すり抜けた機密トークンを**出力側で**フィルタリング
  - ここで言うのは FM 内部のトークンではない（そこにはアクセスできない）

| 方法（How?） | 内容 |
|---|---|
| カスタムの前処理 / 後処理ハンドラー | 推論エンドポイントの前後に配置 |
| **パターンマッチング** | 機密情報を特定（RegEx など） |
| **固有表現抽出（Named Entity Recognition, NER）** | 機密情報を特定。**Amazon Comprehend** を利用できる |

- さらに良いのは、**データの取り込み（ingestion）時にも**これを行うこと
