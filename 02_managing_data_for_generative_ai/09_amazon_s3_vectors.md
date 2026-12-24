# Amazon S3 Vectors（Amazon S3 Vectors）

> 参照ページ: p.145–150

## Amazon S3 Vectors の概要

> 参照ページ: p.145

![Amazon S3 Vectors の構成図（スライド p.145）](images/09_p145_s3_vectors_architecture.png)

- **最大 90% 安価**（しかも、はるかにシンプル）
- 利用の流れ：

| 手順 | 内容 |
|---|---|
| 1 | **S3 vector bucket** を作成する |
| 2 | **vector index** を作成する（**次元数（dimensions）**と**距離メトリック（distance metric）**を指定） |
| 3 | **put_vectors** でベクトル埋め込み（vector embeddings）を保存する（メタデータは任意のものを含められる） |
| 4 | **query_vectors** でクエリする |

## S3 Vectors の Put リクエストの例

> 参照ページ: p.146

- 例（スライドのコード）：

```python
s3vectors.put_vectors(
    vectorBucketName="media-embeddings",   
    indexName="movies",   
    vectors=[
        {
            "key": "Star Wars",
            "data": {"float32": embeddings[0]},
            "metadata": {"source_text": texts[0], "genre":"scifi"}
        },
        {
            "key": "Jurassic Park",
            "data": {"float32": embeddings[1]},
            "metadata": {"source_text": texts[1], "genre":"scifi"}
        },
        {
            "key": "Finding Nemo",
            "data": {"float32": embeddings[2]},
            "metadata": {"source_text": texts[2], "genre":"family"}
        }
    ]
)
```

## 代替 API：s3vectors-embed-cli

> 参照ページ: p.147

![S3 Vectors Embed CLI の GitHub README 画面（スライド p.147）](images/09_p147_embed_cli_readme.png)

- **boto3** や **AWS CLI** も使えるが、**S3 Vectors 専用の CLI** もある（**GitHub でオープンソース**として公開）

| コマンド | 内容 |
|---|---|
| **s3vectors-embed put** | テキストや画像を **Bedrock** で埋め込みに変換し、保存する |
| **s3vectors-embed query** | クエリの埋め込みを生成し、vector index に対してクエリする |

## 埋め込みの生成方法と Bedrock との統合

> 参照ページ: p.148

![Bedrock コンソールの Knowledge Base 作成画面：Configure data storage and processing（スライド p.148）](images/09_p148_kb_vector_store_console.png)

| 方法 | 内容 |
|---|---|
| **自分で生成** | **埋め込みモデルで自分のベクトルを生成**して保存できる |
| **Bedrock Knowledge Bases** | **完全に統合**されており、すべてを管理してくれる。Vector store type の選択肢：Amazon OpenSearch Serverless、**Amazon S3 Vectors - Preview**、Amazon Aurora PostgreSQL Serverless、Amazon Neptune Analytics (GraphRAG) |
| **SageMaker Unified Studio** | **SageMaker Unified Studio 内の Bedrock** とも統合されている |

## S3 Vectors の詳細

> 参照ページ: p.149

| 項目 | 内容 |
|---|---|
| **整合性** | **強い整合性（strongly consistent）**。新たに追加したデータはすぐに利用可能 |
| **最適化** | ベクトルデータは時間とともに**価格性能（price performance）**に合わせて自動的に最適化される |
| **性能** | ただし、実際の性能としてうたわれているのは **100ms〜1s** にとどまる |
| **上限** | **バケットあたり最大 10,000 インデックス**（インデックスあたり **20 億（2B）ベクトル**） |

```mermaid
flowchart LR
    A["Amazon S3 Vectors<br/>クエリ頻度の低いベクトル"] -->|"コピー（エクスポート）"| B["Amazon OpenSearch Service<br/>性能が重要なクエリ"]

    classDef storage fill:#3F8624,stroke:#2a5a18,color:#fff
    classDef db fill:#C925D1,stroke:#7d1782,color:#fff
    class A storage
    class B db
```

※ スライドの文章から作成した図（スライドに図はありません）

| 観点 | 階層型検索戦略（tiered search strategy） | OpenSearch with S3 Vectors engine |
|---|---|---|
| **内容** | **性能が重要なクエリ**向けに AWS が推奨する、**OpenSearch とのハイブリッド構成** | **S3 Vectors をバックエンド**として OpenSearch の機能を利用できる |
| **S3 Vectors の使い方** | **クエリ頻度の低いベクトルにのみ**使う。この目的のため **OpenSearch との連携機能**を持つ | バックエンド |
| **注意・制約** | S3 から OpenSearch へデータを**コピー（エクスポート）**するため、気をつけないと**両方の料金**を払うことになる | **OpenSearch のマネージドクラスターでのみ**動作 |

## S3 Vectors のベストプラクティス

> 参照ページ: p.150

| 対象 | ベストプラクティス | 補足 |
|---|---|---|
| **ベクトルの挿入・削除** | **大きなバッチ（API 呼び出しあたり 500 件）**で行う | – |
| **小さなバッチの場合** | **同時リクエスト（concurrent requests）**を使う | **最大 2500 ベクトル/秒**まで可能 |
| **クエリ** | **リトライの仕組み**を用意する | インデックスあたり**毎秒数百件**までしかサポートされず、それを超えると **429 エラー**になる |
| **インデックス** | 可能なら**複数のインデックス**を使う | インデックスごとの性能が向上する。**データ分離、マルチテナンシー**にも役立つ |
| **メタデータフィールド** | フィルタリングが不要なら **non-filterable** に設定する | – |
