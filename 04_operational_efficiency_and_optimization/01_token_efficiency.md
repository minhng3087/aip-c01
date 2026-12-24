# トークン効率（Token Efficiency）

> 参照ページ: p.285–287

## トークンの見積もりと追跡（Token Estimation and Tracking）

> 参照ページ: p.285

| 観点 | 内容 |
|---|---|
| **Bedrock の CountTokens API** | 実際に推論を実行せずに、指定したリクエストの**トークン数を返す** |
| **CountTokens API のモデルによる違い** | モデルによって挙動は異なる |
| **CountTokens API のコスト** | **かからない** |
| **見積もりの用途** | 推論の前に**コストを見積もる** / プロンプトを**トークン上限内に収める**よう最適化する |

- **CloudWatch** でもトークン数を追跡できる（**出力側**も対象）

| CloudWatch メトリクス | 内容 |
|---|---|
| **InputTokenCount** | 入力トークン数 |
| **outputTokenCount** | 出力トークン数 |

## CloudWatch で監視できるその他の項目

> 参照ページ: p.286

![Amazon Bedrock から Amazon CloudWatch へのメトリクス連携（スライド p.286）](images/01_p286_bedrock_to_cloudwatch.png)

- 以下のメトリクスは**追加の最適化の機会**を見つけるのに使える

| 監視対象 | メトリクス |
|---|---|
| **リクエスト** | 件数、時間 |
| **ストリーミング** | **TTFT（Time to First Token）** |
| **呼び出し時のエラー** | **Throttles / サーバーエラー / クライアントエラー** |
| **モデル** | **レイテンシー、呼び出し回数、Throttles** |
| **トークン数** | 入力 / 出力 |

## その他のトークン効率化テクニック

> 参照ページ: p.287

```mermaid
mindmap
  root(("トークン効率化"))
    ("Context Window Optimization / Context Pruning")
      ("RAG データのチャンク化と取得チャンク数の制限")
      ("メタデータでチャンクをフィルタリング")
      ("古い会話履歴の要約・削除")
    ("Response Size Controls / Response Limiting")
      ("maxTokens")
      ("プロンプトで長さを指定")
      ("few-shot 例で冗長さを示す")
      ("JSON 出力")
    ("Prompt Compression")
      ("小さいモデルで要約")
      ("Knowledge Bases を利用")
```

※ スライドの文章から作成した図（スライドに図はありません）

| テクニック | 具体的な方法 |
|---|---|
| **コンテキストウィンドウの最適化（Context Window Optimization / Context Pruning）** | - RAG データをチャンク化し、**取得するチャンク数を制限**する<br>- **メタデータでチャンクをフィルタリング**し、無関係なものを除外する<br>- 会話履歴の古い部分を**要約**する（または削除する） |
| **レスポンスサイズの制御（Response Size Controls / Response Limiting）** | - **maxTokens** を使う<br>- 望ましい長さをプロンプトに組み込む（例：「50 語以内で回答して」）<br>- **few-shot** の例で望ましい冗長さを示す<br>- **JSON 出力**で形式・長さを強制する |
| **プロンプト圧縮（Prompt Compression）** | - **小さいモデル**で長いチャットや文書を要約してから、大きいモデルに送る<br>- プロンプトに文書全体を入れる代わりに **Knowledge Bases** を使う |
