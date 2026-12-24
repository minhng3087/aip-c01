# Humans in the Loop

> 参照ページ: p.259

## Humans in the Loop

> 参照ページ: p.259

![AI Application（rate my response!）→ Amazon API Gateway → AWS Lambda → Amazon DynamoDB（スライド p.259）](images/05_p259_human_feedback_architecture.png)

| 方法 | 内容 |
|---|---|
| **Human augmentation pattern** | **ローテク**でもよい。AI が**下書き**を作り、人間が**仕上げる** |
| **エスカレーション基準** | 複雑・不確実なケースを**人間の専門家にルーティング**。**信頼度スコア（confidence scores）**や**リスク評価**に基づき、AI システムに実装できる |
| **人間のフィードバック** | 出力が良かったかを人間に聞き、**継続的な改善**につなげる |

| フィードバックの構成要素 | 役割 |
|---|---|
| **API Gateway** | 前段に置いてフィードバックを収集 |
| **DynamoDB** | フィードバックを保存。後で分析できるように**インデックス**を付け、どの**モデル / バリアント**が好まれるかの測定に使う |
