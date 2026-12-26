# Amazon DocumentDB

> 参照ページ: p.566

## Amazon DocumentDB とは

> 参照ページ: p.566

```mermaid
flowchart LR
    P["PostgreSQL / MySQL など"] -->|"AWS による実装"| A["Amazon Aurora"]
    M["MongoDB<br/>（NoSQL データベース）"] -->|"AWS による実装"| D["Amazon DocumentDB"]
    class A,D db
    classDef db fill:#C925D1,stroke:#7d1782,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

| 観点 | 内容 |
|---|---|
| **位置づけ** | Aurora が PostgreSQL / MySQL などの「AWS による実装」であるのと同じく、DocumentDB は **MongoDB**（**NoSQL データベース**）の AWS による実装 |
| **MongoDB の用途** | **JSON データ**の保存、クエリ、インデックス作成 |
| **デプロイの考え方** | Aurora と似た「deployment concepts」 |
| **運用形態** | **フルマネージド** |
| **可用性** | **3 AZ** にわたるレプリケーションで**高可用性** |
| **ストレージ** | **10GB 単位で自動的に拡張** |
| **スケーリング** | **毎秒数百万リクエスト**のワークロードまで自動的にスケール |
