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

※ スライドの文章から作成した図（スライドに図はありません）

- Knowledge Base（KB）から取得した**検索拡張生成（RAG）用の検索結果の関連度を高める**ためのもの
- **クエリに対する各チャンクの関連度**を計算し、その順に結果を並べ替える
- 利用方法は 2 通り

| 方法 | 内容 |
|---|---|
| API の **Rerank** 操作 | 任意のドキュメントを、クエリとの関連度でランク付けできる |
| Knowledge Base 呼び出し時に指定 | Knowledge Base へのリクエストで**リランカーモデルを指定**する |

- 現在選択できるモデル：**Amazon** または **Cohere** のモデル
  - 利用できる**リージョンは限定的**
