# エンタープライズ統合（Enterprise Integration）

> 参照ページ: p.71–72

## 社内データの統合とクロスアカウントアクセス

> 参照ページ: p.71

```mermaid
flowchart LR
    S3["Amazon S3"] --> KB["Amazon Bedrock<br/>Knowledge Bases"]
    CF["Atlassian Confluence"] --> KB
    SP["SharePoint"] --> KB
    KB --> VS[("ベクトルストア")]

    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
    classDef storage fill:#3F8624,stroke:#2a5a18,color:#fff
    classDef io fill:#4a86c8,stroke:#1f4e79,color:#fff
    class KB ml
    class S3 storage
    class CF,SP,VS io
```

※ スライドの文章から作成した図（スライドの図はアイコンのみで、接続線はありません）

| 社内データの統合 | 内容 |
|---|---|
| **統合ポイント** | **Bedrock Knowledge Bases** が、社内データ / 文書管理システムとの**統合ポイント** |
| **対象の例** | **S3、SharePoint、Atlassian Confluence** など |
| **統合先** | Bedrock がこのデータを**ベクトルストアに統合**する |

```mermaid
flowchart LR
    subgraph A2["OpenSearch のアカウント"]
        OS["Amazon OpenSearch Service<br/>remote-inference connector"]
    end
    subgraph A1["Bedrock のアカウント"]
        R["AWS IAM ロール<br/>InvokeModel を許可"]
        BM["Amazon Bedrock<br/>モデル"]
    end
    OS -->|"InvokeModel"| R
    R --> BM

    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
    classDef db fill:#C925D1,stroke:#7d1782,color:#fff
    classDef mgmt fill:#8C4FFF,stroke:#5a2fb3,color:#fff
    class BM ml
    class OS db
    class R mgmt
```

※ スライドの文章から作成した図（スライドに図はありません）

| クロスアカウントアクセス（Cross-account access） | 内容 |
|---|---|
| **試験での扱い** | **どの試験にも出る** |
| **具体的シナリオ** | **Bedrock モデルと OpenSearch が別アカウント**にある |
| **OpenSearch 側の機能** | **アカウントをまたいだセマンティック検索**をサポートする **remote-inference connector** がある |
| **必要な権限** | それでも**適切な IAM ロール**が必要。**Bedrock 側のアカウント**に、**OpenSearch 側のアカウントからの InvokeModel アクセスを許可するロール**が必要 |

## イベント駆動アーキテクチャ

> 参照ページ: p.72

- **イベント駆動アーキテクチャ（Event-Driven architecture）**
  - 下流システムとの統合時に**疎結合**（loose coupling）を実現する
  - **SQS、Kafka**、またはその他の **pub/sub システム**

![イベント駆動アーキテクチャ：Document Upload → Amazon EventBridge → AWS Lambda（AI Orchestrator / AWS bedrock）→ SQS Queue → CRM / Ticketing System / Data Warehouse（スライド p.72）](images/09_p72_event_driven_architecture.png)
