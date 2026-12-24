# 応答性の高い AI システムの構築（Building Responsive AI Systems）

> 参照ページ: p.295–296

## 並列リクエスト・ストリーミング・Latency-optimized inference

> 参照ページ: p.295

```mermaid
flowchart LR
    O["Orchestrator"] --> W1["Worker"]
    O --> W2["Worker"]
    O --> W3["Worker"]
    W1 --> S["Synthesizer"]
    W2 --> S
    W3 --> S
```

| テクニック | 内容 |
|---|---|
| **並列リクエスト** | 複雑なワークフローで使う。**マルチエージェントのワークフロー**を並列実行する。**Step Functions** でも可能 |
| **キャッシュ / 事前計算** | 予測可能なクエリが対象 |
| **レスポンスストリーミング（Response streaming）** | – |
| **基盤モデル（FM）の Latency-optimized inference** | **Bedrock の機能**。API 呼び出しで `performanceConfig={'latency': 'optimized'}` を指定する |

| Latency-optimized inference で最適化される指標 | 意味 |
|---|---|
| **TTFT** | Time to First Token |
| **OTPS** | Output Tokens per Second |
| **E2E** | End to End Latency |

## その他の応答性向上のテクニック

> 参照ページ: p.296

| テクニック | 内容 |
|---|---|
| **Amazon Bedrock Intelligent Prompt Routing** を使う | **複雑さ**に応じてリクエストを異なるモデルに振り分ける |
| **プロンプトを簡潔に**保つ | 途中で切り捨てられた場合に備え、**重要なことを先頭**に置く |
| **コンテキストの刈り込み（Context pruning）** | 価値のない、または重複する **RAG の結果を捨てる** |
| **レスポンスサイズを制限**する | – |
| **複雑なタスクを分割**する | – |
