# Amazon Bedrock のリランカーモデル（Re-Ranker Modules in Bedrock）

> 参照ページ: p.192

## リランカーモデルの概要

> 参照ページ: p.192

```mermaid
flowchart LR
    Q["クエリ"] --> KB["Amazon Bedrock<br/>Knowledge Base<br/>検索結果のチャンク"]
    KB --> R["Amazon Bedrock<br/>リランカーモデル<br/>Amazon または Cohere"]
    R --> O["関連度順に並べ替えた結果"]

    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
    classDef io fill:#4a86c8,stroke:#1f4e79,color:#fff
    class KB,R ml
    class Q,O io
```

※ スライドの文章から作成した図（スライドに図はありません）。Knowledge Base 呼び出し時に使う場合の流れ

| 観点 | 内容 |
|---|---|
| **目的** | Knowledge Base（KB）から取得した**検索拡張生成（RAG）用の検索結果の関連度を高めようとする**もの |
| **仕組み** | **クエリに対する各チャンクの関連度**を計算し、その順に結果を並べ替える |
| **利用方法 1：API の Rerank 操作** | **任意のドキュメント**を、クエリとの関連度でランク付けできる |
| **利用方法 2：Knowledge Base 呼び出し時** | Knowledge Base へのリクエストで**リランカーモデルを指定**できる |
| **選択できるモデル** | 現在は **Amazon** または **Cohere** のモデル。利用できる**リージョンは限定的** |
