# 構造化データの扱い（Dealing with Structured Data）

> 参照ページ: p.76–81

## 構造化データ：Bedrock API リクエスト

> 参照ページ: p.77

- Bedrock は一般的に、リクエストのペイロードが **JSON 形式**であることを期待する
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

| 観点 | 内容 |
|---|---|
| **課題** | **生テキストは構造を失うことがある**。見出し・セクション・メタデータ・表がテキストの海に埋もれてしまう。一方、生成 AI（GenAI）は**構造を好む** |
| **対策の一つ** | 非構造化テキストを **HTML など構造を保持できる形式に変換**する |
| **効果** | モデルがデータの構造や構成を**より理解しやすくなる** |
| **有効な例** | **OCR や PDF のテキスト**など |

| 手段 | 役割 |
|---|---|
| **pandoc、Amazon Textract、Amazon Comprehend** など | 生テキストや画像からの**構造の抽出**に役立つ |
| **AWS Glue** | この変換を行う取り込みパイプライン（ingestion pipeline）を動かす基盤になりうる |
| **Bedrock Data Automation（BDA）** | この変換を行う**より新しい方法**（詳細は後述） |

## データ分割のための区切り文字列（Divider Strings）

> 参照ページ: p.80

![HTML の見出しを区切り文字列に変換する例（スライド p.80）](images/01_p80_html_to_divider_strings.png)

- ベクトルストアへデータを**チャンク分割**する際、**区切り文字列（divider strings）**を使うとチャンク分割が改善できる

| 実現方法の例 | 内容 |
|---|---|
| **Knowledge Base の Lambda Preprocessor** | HTML タグを区切り文字列に**その場で（on the fly）変換**できる |
| **AWS Glue ETL** | パイプラインの一部として変換することもできる |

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

- Bedrock の **Converse API** は、次の 2 つを含む **JSON 出力（JSON output）**を必要とする

| 要素 | 内容 |
|---|---|
| **Role** | 「誰が話しているか」を表す |
| **Content** | – |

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
