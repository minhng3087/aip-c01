# コスト効率の良いモデル選択（Cost-Effective Model Selection）

> 参照ページ: p.288–289

## コストと能力のトレードオフ（Cost / Capability Tradeoff）

> 参照ページ: p.288

- 本当に**最大・最も高価なモデル**が必要か？
- 「賢さ」が **RAG やツール利用**側にあるなら、**小さいモデル**で十分なこともある
- 小さいモデルは**前処理**でも役立つ
  - 要約、圧縮、分類、チャンク化など：博士レベルの賢さは不要

## クエリの複雑さに応じた段階的利用：動的ルーティング（Dynamic Routing）

> 参照ページ: p.288

```mermaid
flowchart TB
    P["Prompt"] --> R["Router Agent"]
    R <--> S["Small model"]
    R <--> M["Medium model"]
    R <--> L["Large model"]
```

- 別名 **Intelligent Prompt Routing**
  - 現在は **Bedrock の機能**としても提供されている
- **クエリの複雑さ**に応じて、異なるモデルへルーティングする
  - ChatGPT も内部ではこの仕組みで動いている
- ルーティングの方法はいろいろある
  - 条件付きの **Flow**、**Lambda**、**Agent Squad**、**Strands**
  - 「複雑さ」をスコアリングする**ツールを持つエージェント**は好適な応用例

## 価格対性能比の測定（Measuring Price : Performance Ratio）

> 参照ページ: p.289

![Amazon Bedrock Evaluations の compare 画面（スライド p.289）](images/02_p289_bedrock_evaluations_compare.png)

- **Amazon Bedrock Evaluations** などのツールで、自分の**プロンプトデータセット**に対する基盤モデルの性能を測定できる
  - **人間**または **LLM の評価者（judge）**、あるいは定義済みメトリクスのみを使用できる
  - Evaluations の **compare** 機能で、異なるモデルの性能を自分のプロンプトで可視化できる
- これを**トークンカウント**と組み合わせてコストを見積もる（または実コストを追跡する）
- これで**根拠のあるトレードオフ**の判断ができる
