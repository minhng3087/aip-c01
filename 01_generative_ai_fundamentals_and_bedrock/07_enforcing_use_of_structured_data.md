# 構造化データの出力を強制する（Enforcing Use of Structured Data）

> 参照ページ: p.62–63

```mermaid
flowchart TB
    Q["構造化された JSON 出力が必要"] --> A["方法 1<br/>プロンプトで指定する"]
    Q --> B["方法 2<br/>Converse API の Tool Use"]
    A --> R["構造化 JSON 出力"]
    B --> R
```

※ スライドの文章から作成した図（スライドに図はありません）

## 方法 1：プロンプトで指定する

> 参照ページ: p.62

| 観点 | 内容 |
|---|---|
| **方法** | **構造化された JSON 出力**が必要だと、**プロンプトでそう指定する**だけ |
| **確実性** | 「信じるしかない」（確実ではない） |
| **効果的な書き方** | **具体的な番号付きの指示**、**提供したスキーマへの参照**、**出力例**を含める |

| スライドのプロンプト例 | 要旨 |
|---|---|
| **役割** | カスタマーレビューを分析してデータを抽出する AI システム |
| **指示 1** | `<input>` タグ内のレビューデータを分析する |
| **指示 2** | 提供されたスキーマに準拠した JSON レスポンスを返す |
| **指示 3** | 必須フィールドが欠けている場合は、利用可能なフィールドを返し、欠けたものは `null` にして、理由を説明する `error` フィールドを追加する |

- プロンプトに含める、有効な JSON レスポンスの例：

```json
{
  "reviewId": "review123",
  "sentiment": 0.9,
  "summary": "Fast delivery and excellent product quality."
}
```

## 方法 2：Converse API の Tool Use

> 参照ページ: p.63

| 観点 | 内容 |
|---|---|
| **方法** | Bedrock の **Converse API** の **Tool Use** を使う |
| **背景** | 最新の FM はすべて、外部の **Tools**（Agentic AI）に接続し、**構造化データをやり取り**する仕組みを持つ |
| **やり方** | **特定のスキーマを期待するツールを呼び出したいように見せかける**だけでよい |
| **効果** | 実際には、**プロンプトに書くだけの場合と比べて良くも悪くもない**。内部的には、結局そうしているだけかもしれない |
| **試験で重要な点** | **プロンプトから構造化 JSON 出力を得られる**こと |
| **別の呼び方** | 「**response format template**」と呼ばれることもある |

```python
tool_list = [
    {
        "toolSpec": {
            "name": "analyze_customer_review",
            "description": "Analyze customer reviews.",
            "inputSchema": {"json": schema}
        }
    }
]

message = {
    "role": "user",
    "content": [
        {"text": instructions},
        {"text": json.dumps({"review": input_data})}
    ],
}

response_converse = client.converse(
    modelId=MODEL_ID,
    messages=[message],
    inferenceConfig={"maxTokens": MAX_TOKENS, "temperature": TEMPERATURE},
    toolConfig={"tools": tool_list, "toolChoice": {"tool": {"name": "analyze_customer_review"}}}
)
```
