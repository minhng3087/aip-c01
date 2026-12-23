# 構造化データの出力を強制する（Enforcing Use of Structured Data）

> 参照ページ: p.62–63

```mermaid
flowchart TB
    Q["構造化された JSON 出力が必要"] --> A["方法 1<br/>プロンプトで指定する"]
    Q --> B["方法 2<br/>Converse API の Tool Use"]
    A --> R["構造化 JSON 出力<br/>response format template"]
    B --> R
```

※ スライドの文章から作成した図（スライドに図はありません）

## 方法 1：プロンプトで指定する

> 参照ページ: p.62

- **構造化された JSON 出力**が必要な場合は？
- 1 つの方法は、**プロンプトでそう指定する**だけ
  - 「信じるしかない」（確実ではない）
  - **具体的な番号付きの指示**、**提供したスキーマへの参照**、**出力例**を含めると効果的
- 例（スライドのプロンプト）の要旨：
  1. `<input>` タグ内のレビューデータを分析する
  2. 提供されたスキーマに準拠した JSON レスポンスを返す
  3. 必須フィールドが欠けている場合は、欠けたフィールドを `null` にし、理由を説明する `error` フィールドを追加する
  - 有効な JSON レスポンスの例：

```json
{
  "reviewId": "review123",
  "sentiment": 0.9,
  "summary": "Fast delivery and excellent product quality."
}
```

## 方法 2：Converse API の Tool Use

> 参照ページ: p.63

- Bedrock の **Converse API** の **Tool Use** を使う方法もある
- 最新の FM は、外部の **Tools**（Agentic AI）に接続し、**構造化データをやり取り**する仕組みを持つ
- そこで、**特定のスキーマを期待するツールを呼び出したいように見せかける**
- 実際には、**プロンプトに書くのと比べて良くも悪くもない**
  - 内部的には、結局そうしているだけかもしれない
- **試験で重要なのは、プロンプトから構造化 JSON 出力を得られる**という点
- これは「**response format template**」と呼ばれることもある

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

response_converse = client.converse(
    modelId=MODEL_ID,
    messages=[message],
    inferenceConfig={"maxTokens": MAX_TOKENS, "temperature": TEMPERATURE},
    toolConfig={"tools": tool_list, "toolChoice": {"tool": {"name": "analyze_customer_review"}}}
)
```
