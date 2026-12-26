# AWS AppSync と生成 AI

> 参照ページ: p.391

## AWS AppSync の特徴

> 参照ページ: p.391

![AppSync の GraphQL API の構成（スライド p.391）](images/07_p391_appsync_graphql_api.png)

| 観点 | 内容 |
|---|---|
| **役割** | アプリやサービスを**データとイベント**に接続する |
| **API** | **GraphQL API** と **Pub/Sub API** |
| **GraphQL** | グラフのクエリ言語（Graph query language）。**異なるソースからデータを取得**し、グラフとして返せる。Facebook が開発 |
| **運用** | **サーバーレス** |
| **ビジネスロジック** | **JavaScript / TypeScript** をサポート |

## 生成 AI アプリケーションでの使い方

> 参照ページ: p.391

| 用途 | 方法 |
|---|---|
| **リアルタイムの FM 推論** | **Lambda を AppSync resolvers と統合**する |
| **GraphQL リクエストをモデルの入力に変換** | **Apache Velocity Template Language（VTL）マッピング**を使う |

- **VTL** は、AppSync が GraphQL リクエストをデータソース向けに変換するために内部で使っているものにすぎない
