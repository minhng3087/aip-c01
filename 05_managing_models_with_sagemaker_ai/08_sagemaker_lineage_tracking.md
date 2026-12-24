# SageMaker Lineage Tracking（クロスアカウントを含む）

> 参照ページ: p.333–336

## SageMaker Lineage Tracking

> 参照ページ: p.333–335

### SageMaker ML Lineage Tracking の概要

> 参照ページ: p.333

![SageMaker が作成した lineage graph のサンプル（スライド p.333）](images/08_p333_lineage_graph.png)

| 観点 | 内容 |
|---|---|
| **役割** | **ML ワークフロー（MLOps）**を作成・保存し、モデルの**継続的な履歴**を保持する |
| **目的** | **監査とコンプライアンス**のための追跡 |
| **追跡エンティティ** | **自動または手動で作成**される |
| **クロスアカウントの lineage** | **AWS Resource Access Manager** と統合する |

### Lineage Tracking のエンティティ

> 参照ページ: p.334

```mermaid
flowchart TB
    E["Experiment"] -->|"Trials のグループ"| T["Trial"]
    T -->|"trial components で構成"| C["Trial component"]
    C --> P["processing jobs"]
    C --> R["training jobs"]
    C --> F["transform jobs"]
```

※ スライドの文章から作成した図（スライドに図はありません）

| エンティティ | 内容 |
|---|---|
| **Trial component** | processing jobs、training jobs、transform jobs |
| **Trial** | trial components で構成されるモデル |
| **Experiment** | 特定のユースケースに対する Trials のグループ |
| **Context** | エンティティの**論理的なグループ** |
| **Action** | ワークフローのステップ、モデルのデプロイ |
| **Artifact** | オブジェクトまたはデータ（例：**S3 バケット**、**ECR のイメージ**） |
| **Association** | **エンティティ同士を接続**する。オプションで **AssociationType** を持つ：**ContributedTo**、**AssociatedWith**、**DerivedFrom**、**Produced**、**SameAs** |

### Lineage エンティティのクエリ

> 参照ページ: p.335

| 観点 | 内容 |
|---|---|
| **クエリの方法** | Python から **LineageQuery API** を使う（**Amazon SageMaker SDK for Python** の一部） |
| **できることの例** | 特定の artifact を使用している**すべてのモデル / エンドポイントなどを検索**する |
| **可視化** | 作成できる。外部の **Visualizer ヘルパークラス**が必要 |

## クロスアカウントの Lineage Tracking（Cross-Account Lineage Tracking）

> 参照ページ: p.336

### Cross-Account Lineage Tracking

> 参照ページ: p.336

```mermaid
flowchart LR
    API["SageMaker AddAssociation API"] --> X["組織の境界を越えた追跡"]
    IAM["必要な IAM ロールと権限"] --> X
    class IAM mgmt
    classDef mgmt fill:#8C4FFF,stroke:#5a2fb3,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

- **組織の境界を越えて**追跡（trace）できる
- **SageMaker AddAssociation API** を使う
  - 加えて、必要な **IAM ロールと権限**
