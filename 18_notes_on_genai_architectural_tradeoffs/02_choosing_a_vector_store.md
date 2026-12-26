# ベクトルストアの選び方（Choosing a Vector Store）

> 参照ページ: p.657–660

## 選択肢の比較

> 参照ページ: p.657

| 選択肢 | 最適な用途 | 選ぶ理由 |
|---|---|---|
| **OpenSearch Service（managed cluster）** | **制御したい**場合の、大規模な**カスタム RAG** | 成熟した検索機能。パフォーマンスチューニング、インデックス設定、ネットワークを**強力に制御**できる |
| **OpenSearch Serverless** | **急増・変動するクエリトラフィック**、**運用負荷を抑えたい**場合 | **クラスターを管理しない**。「**サーバーレス RAG**」の適切なデフォルト |
| **Amazon Kendra** | **権限付きのエンタープライズ文書検索** | エンタープライズコンテンツ向けに構築され、**ドキュメントレベルの ACL** を適用する（**SharePoint / Confluence / Box** の場合は非常に大きな利点） |
| **Aurora PostgreSQL + pgvector** | 1 つのシステムで「**RAG + リレーショナルデータ**」 | すでにリレーショナルデータ + メタデータフィルター + **トランザクション**がある。**同じ DB** にベクトル類似度を追加する |
| **Neptune Analytics** | 「**RAG + グラフの関係性**」とハイブリッド推論（hybrid reasoning） | **関係性が重要**な場合に最適（**不正グループ（fraud rings）**、サプライチェーン、IAM グラフ）+ トラバーサル内でのベクトル検索 |
| **Amazon S3 Vectors** | **超大規模**で**コスト最適化**されたベクトルストレージ（特に S3 のデータ） | S3 の**専用ベクトルストア**。大幅なコスト削減 + シンプルな「**インフラ不要**」の運用をうたうが、**レイテンシーが高くなる可能性**がある |

| 選択肢 | コスト | 運用負荷 |
|---|---|---|
| **OpenSearch Service（managed cluster）** | \$\$–\$\$\$（**常時稼働**） | 中（Medium） |
| **OpenSearch Serverless** | \$–\$\$（**使用量ベース**） | 低（Low） |
| **Amazon Kendra** | \$\$\$ | 非常に低い（Very low） |
| **Aurora PostgreSQL + pgvector** | \$\$（サイズ / HA によって異なる） | 中（Medium） |
| **Neptune Analytics** | \$\$–\$\$\$ | 中（Medium） |
| **Amazon S3 Vectors** | \$（非常にコスト重視） | 非常に低い（Very low） |

| 選択肢 | セキュリティとコンプライアンス | 主な制限・注意点 |
|---|---|---|
| **OpenSearch Service（managed cluster）** | VPC パターン、**きめ細かなアクセス制御**（設定によって異なる） | **プロビジョニングした容量に課金**される。チューニングが重要 |
| **OpenSearch Serverless** | **IAM 中心**のパターン。プロビジョニング型より設定項目が少ない | **チューニングの制御が少ない**。性能の予測しやすさは変動する可能性がある |
| **Amazon Kendra** | **強力なエンタープライズセキュリティ体制** | 「ベクトル DB の細かい調整」は少ない。大企業での導入では**コストが高くなる可能性**がある |
| **Aurora PostgreSQL + pgvector** | 強力なコンプライアンス対応 + DB ガバナンス。AWS によると **GovCloud** で動作する | **pgvector の有効化**と**正しいバージョン**が必要。**スケーリングと ANN チューニングは利用者の仕事** |
| **Neptune Analytics** | **規制対象の業界**に適している。グラフのガバナンスパターン | **分析エンジン**である。**ベクトルのロードに制約**がある（例：Neptune DB のスナップショットからはロードできない） |
| **Amazon S3 Vectors** | S3 の**耐久性 / 可用性モデル**を継承。IAM ベースのアクセスパターン | **メタデータ / フィルタリングの制限**（例：Bedrock KB と使う場合の、ベクトルごとのメタデータ制限）。**非常に遅くなる可能性**がある |

## 問題文のキーワードから選ぶ

> 参照ページ: p.658

| 問題文に出てくる内容 | 選ぶもの |
|---|---|
| SharePoint / Confluence / ドキュメントの権限 / 「**既存の ACL を尊重しなければならない**（must respect existing ACLs）」 | **Kendra** |
| **グラフの関係性**（「誰が誰を知っているか」、不正グループ、リネージ、依存関係グラフ） | **Neptune Analytics** |
| すでに **Postgres** を使用 + **結合 / トランザクション** + ベクトル検索が必要 | **Aurora + pgvector** |
| **巨大なベクトルコーパス** + コストの圧力 + ベクトルの大半が **S3 オブジェクト**に紐づく | **S3 Vectors** |
| **完全な検索プラットフォーム** + **多くのチューニング制御**が必要 | **OpenSearch managed** |
| **予測できないトラフィック** + 「**運用を最小化**（minimize ops）」 | **OpenSearch Serverless** |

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
