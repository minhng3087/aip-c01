# ベクトルストアを最新に保つ（Keeping your Vector Store Up to Date）

> 参照ページ: p.189–191

## ベクトルストアの同期方法

> 参照ページ: p.189

- 新規データ・変更データと**ベクトルストアを同期させ続ける仕組み**が必要

| 仕組み | 英語表記 |
|---|---|
| **増分更新** | Incremental updates |
| **リアルタイムの変更検知** | Real-time change detection |
| **自動同期** | Automated synchronization |
| **スケジュール実行の更新パイプライン** | Scheduled refresh pipelines |

- **Amazon EventBridge** が役立つ（EventBridge の詳細は後述）

## データソースから Bedrock への同期アーキテクチャ

> 参照ページ: p.190

![ベクトルストアを最新に保つ構成：データソース、Amazon EventBridge、AWS Lambda（connector）、Amazon Bedrock（スライド p.190）](images/12_p190_vector_store_update_flow.png)

## ベクトルインデックスのメンテナンス（Vector Index Maintenance）

> 参照ページ: p.191

![Vector Index Maintenance：Amazon EventBridge → AWS Batch → Amazon OpenSearch Service（スライド p.191）](images/12_p191_vector_index_maintenance.png)

| 観点 | 内容 |
|---|---|
| **課題** | 時間の経過とともに**ドリフト（drift）**や**断片化（fragmentation）**が問題になりうる |
| **EventBridge** | **定期トリガー**をスケジュールし、インデックスを再構築できる |
| **AWS Batch** | そのトリガーから、下記を実行するジョブを**キューに入れる**ことができる |

```mermaid
flowchart TB
    A["新しい埋め込み（embeddings）を作成"] --> B["新しいベクトル DB を作成"]
    B --> C["新しいベクトル DB を検証"]
    C --> D["古いものから新しいものへ切り替え"]
```

※ スライドの文章から作成した図（AWS Batch のジョブの内容。この手順の図はスライドにありません）
