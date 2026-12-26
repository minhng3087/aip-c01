# Amazon Athena

> 参照ページ: p.524–525

## Athena とは

> 参照ページ: p.524

| 観点 | 内容 |
|---|---|
| **役割** | **S3 用のインタラクティブなクエリサービス（SQL）** |
| **データのロード** | **不要**。データは **S3 に置いたまま** |
| **内部エンジン** | **Presto** |
| **運用** | **サーバーレス** |
| **対応データ** | 非構造化、半構造化、構造化 |
| **圧縮形式** | Snappy、Zlib、LZO、Gzip |

### 対応データ形式

> 参照ページ: p.524

| 形式 | 特徴 |
|---|---|
| **CSV、TSV** | 人が読める（human readable） |
| **JSON** | 人が読める（human readable） |
| **ORC** | **列指向**（columnar）、**分割可能**（splittable） |
| **Parquet** | **列指向**（columnar）、**分割可能**（splittable） |
| **Avro** | **分割可能**（splittable） |

## Athena の利用例

> 参照ページ: p.525

- **Web ログ**に対する**アドホッククエリ**
- **Redshift** にロードする前の**ステージングデータ**に対するクエリ
- **S3 にある CloudTrail / CloudFront / VPC / ELB などのログ**の分析

### Athena の統合先（Integration）

> 参照ページ: p.525

```mermaid
flowchart TB
    S["Amazon S3"] --- A["Amazon Athena"]
    A --- N["ノートブック<br/>Jupyter、Zeppelin、RStudio"]
    A --- Q["Amazon QuickSight"]
    A ---|"ODBC / JDBC"| V["その他の可視化ツール"]
    class S storage
    class A,Q analytics
    classDef storage fill:#3F8624,stroke:#2a5a18,color:#fff
    classDef analytics fill:#1166BB,stroke:#0b4580,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）
