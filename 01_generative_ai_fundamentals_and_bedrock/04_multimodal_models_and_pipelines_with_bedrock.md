# Bedrock のマルチモーダルモデルとパイプライン（Multimodal Models and Pipelines with Bedrock）

> 参照ページ: p.52–53

## マルチモーダルモデルとは

> 参照ページ: p.52

```mermaid
flowchart TB
    I["画像<br/>ニワトリの写真"] --> M["Multimodal embedding model"]
    T["テキスト<br/>This is some text about chickens."] --> M
    M --> E["Embedding vector"]
    E --> V[("Vector DB")]
```

| 観点 | 内容 |
|---|---|
| **マルチモーダル（Multimodal）** | **異なるメディアタイプを組み合わせる**こと（テキスト、画像、音声、動画、ドキュメントなど） |
| **モデルの例** | テキスト、テキストのスキャン画像、人の発話、PDF などを受け付けるモデル |
| **必要なもの** | **メディアタイプごとに専用のエンコーダー** |
| **Bedrock のモデル** | 利用できるモデルの一部はマルチモーダル。例：**Claude、Nova、Titan** |
| **マルチモーダル embedding モデル** | 異なるメディアタイプを**互換性のある embedding ベクトル**に変換できる |
| **検索方法** | 画像 / テキスト / 動画などの embedding ベクトルをモデルで取得し、**ベクトル DB で最も近いもの**を探す |

## マルチモーダル入力データの準備

> 参照ページ: p.53

| 観点 | 内容 |
|---|---|
| **Titan Multimodal Embeddings G1 の入力形式** | **画像データを base64 エンコード**した**構造化 JSON** を渡す必要がある |
| **渡せるもの** | テキスト、画像、またはその両方 |
| **変換する場所** | **データ処理パイプライン**のどこかの時点でこの変換を行う必要がある。SageMaker？ Glue？（後の章で扱う） |

```python
model_id = "amazon.titan-embed-image-v1"
input_text = "A chicken"
with open("/path/to/image", "rb") as chick_pic:
    input_image = base64.b64encode(chick_pic.read()).decode('utf8')

body = json.dumps({
    "inputText": input_text,
    "inputImage": input_image,
})
```
