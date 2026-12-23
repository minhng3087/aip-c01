# Humans in the Loop

> 参照ページ: p.259

## Humans in the Loop

> 参照ページ: p.259

![AI Application（rate my response!）→ Amazon API Gateway → AWS Lambda → Amazon DynamoDB（スライド p.259）](images/05_p259_human_feedback_architecture.png)

- **ローテク**でもよい
  - 「**Human augmentation pattern**」：AI が**下書き**を作り、人間が**仕上げる**
- AI システムに**エスカレーション基準**を実装できる
  - 複雑・不確実なケースを**人間の専門家にルーティング**
  - **信頼度スコア（confidence scores）**や**リスク評価**に基づく
- **人間のフィードバック**で**継続的な改善**が可能
  - **API Gateway** を前段に置いてフィードバックを収集し、出力が良かったかを人間に聞く
  - フィードバックを **DynamoDB** に保存
    - 後で分析できるように**インデックス**を付ける
    - どの**モデル / バリアント**が好まれるかの測定に使う
