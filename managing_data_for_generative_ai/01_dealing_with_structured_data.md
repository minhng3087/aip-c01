# 構造化データの扱い（Dealing with Structured Data）

> 参照ページ: p.76–81

## 構造化データ：Bedrock API リクエスト

> 参照ページ: p.77

- Bedrock は一般的に、リクエストのペイロードを **JSON 形式**で受け取る
  - 通常、これは利用するモデルの**ネイティブな構造（native structure）**そのもの
- 例（スライドのコード）：Amazon Titan Text G1 - Express へのリクエスト

```python
from botocore.exceptions import ClientError

# Create an Amazon Bedrock Runtime client.
brt = boto3.client("bedrock-runtime")

# Set the model ID, e.g., Amazon Titan Text G1 - Express.
model_id = "amazon.titan-text-express-v1"

# Define the prompt for the model.
prompt = "Describe the purpose of a 'hello world' program in one line."

# Format the request payload using the model's native structure.
native_request = {
    "inputText": prompt,
    "textGenerationConfig": {
        "maxTokenCount": 512,
        "temperature": 0.5,
        "topP": 0.9
    },
}

# Convert the native request to JSON.
request = json.dumps(native_request)

try:
    # Invoke the model with the request.
    response = brt.invoke_model(modelId=model_id, body=request)
```

## SageMaker AI エンドポイント向けの構造化データ

> 参照ページ: p.78

| 項目 | 内容 |
|---|---|
| 入出力形式 | SageMaker でデプロイしたモデルは、**特定の入出力形式**を期待する |
| LLM の場合 | 通常は **JSON** |
| 従来型 ML の場合 | **CSV** などの場合もある |
| 整形の責任 | **SageMaker は入力を整形してくれない**。整形は**アプリとエンドポイント側の責任** |

- 例（スライドのコード）：

```python
body=json.dumps( {
    "max_tokens": max_tokens,
    "system": system_prompt,
    "messages": messages } )
response =
bedrock_runtime.invoke_model(
    body=body,
   modelId=anthropic.claude-3-haiku-20240307-v1:0")
response_body =
json.loads(response.get('body').read())
```

## 非構造化テキストの扱い

> 参照ページ: p.79

![生テキストを HTML に変換する例（スライド p.79）](images/01_p79_raw_text_to_html.png)

- 上：生テキスト（Chapter 3 Chicken Clucking Patterns / This chapter presents results / Table of results 1 2 3 / Conclusion）
- 下：HTML に変換した結果。見出しは `<h1>` / `<h2>`、本文は `<p>`、結果の表は `<table>`（Item / Value の行）で表される

- **生テキストは構造を失いやすい**。生成 AI（GenAI）は**構造を好む**
  - 見出し・セクション・メタデータ・表が、テキストの中に埋もれてしまう
- 対策の一つ：非構造化テキストを **HTML など構造を保持できる形式に変換**する
  - モデルがデータの構造や構成を理解しやすくなる
  - **OCR や PDF のテキスト**などに有効
- 生テキストや画像から構造を抽出するツール：**pandoc、Amazon Textract、Amazon Comprehend**
- この変換を行う取り込みパイプライン（ingestion pipeline）は **AWS Glue** 上で動かすこともできる
- 新しい方法は **Bedrock Data Automation（BDA）**（詳細は後述）

## データ分割のための区切り文字列（Divider Strings）

> 参照ページ: p.80

![HTML の見出しを区切り文字列に変換する例（スライド p.80）](images/01_p80_html_to_divider_strings.png)

- 上：`<h1>Executive Summary</h1>`、`<h2>Key Risks</h2>` の見出しを含む HTML
- 下：見出しが `<SECTION_BREAK:Executive Summary>`、`<SECTION_BREAK:Key Risks>` という区切り文字列に置き換わる（本文はそのまま）

- ベクトルストアへデータを**チャンク分割**する際、**区切り文字列（divider strings）**を使うとチャンク分割が改善できる
- 実現方法の例：

| 方法 | 内容 |
|---|---|
| **Knowledge Base の Lambda Preprocessor** | HTML タグを区切り文字列に**その場で（on the fly）変換**する |
| **AWS Glue ETL** | パイプラインの一部として変換する |

- 例（スライドの Lambda コード）：

```python
def handler(event, context):
    html = event["text"]

    html = html.replace("<h1", "<SECTION_BREAK><h1")
    html = html.replace("<h2", "<SUBSECTION_BREAK><h2")

    return {"text": html}
```

## 会話用のデータ整形

> 参照ページ: p.81

- Bedrock の **Converse API** は、次を含む **JSON** を必要とする
  - **Role**
  - **Content**
- **role** は「誰が話しているか」を表す
- 会話履歴の例（スライドより）：

```json
{
  "messages": [
    {
      "role": "user",
      "content": [{ "text": "You're a chicken expert. Ready?" }]
    },
    {
      "role": "assistant",
      "content": [{ "text": "Absolutely—let's talk chickens!" }]
    },
    {
      "role": "user",
      "content": [{ "text": "How fast can a chicken run?" }]
    }
  ]
}
```
