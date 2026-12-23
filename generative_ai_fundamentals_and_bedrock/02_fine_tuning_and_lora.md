# Bedrock における Fine-Tuning と LoRA

> 参照ページ: p.25–28

## Bedrock における基盤モデルの Fine-Tuning（Fine-Tuning Foundation Models in Bedrock）

> 参照ページ: p.25–27

```mermaid
flowchart LR
    A["既存の LLM"] --> B{"学習データの種類"}
    B -->|"ラベル付き<br/>prompt / completion のペア"| C["Fine-tuning<br/>Custom Models"]
    B -->|"ラベルなし<br/>テキストのみ"| D["Continued Pre-Training"]
    C --> E["カスタムモデル<br/>通常のモデルと同様に利用"]
    D --> E
```

※ スライドの文章から作成した図（スライドに図はありません）

### Fine-tuning とは

> 参照ページ: p.25

- 既存の大規模言語モデル（LLM）を**自分のユースケースに適応**させる
- **自分のデータ**（大量になることもある）で**追加学習**する
  - 望む結果を得るために長い会話を組み立てる必要がなくなる（**プロンプトエンジニアリング**（prompt engineering / prompt design）の手間が減る）
  - 長期的には**トークンの節約**になる
- fine-tuning したモデルは他のモデルと同じように使える
- **fine-tuning 済みモデルをさらに fine-tuning** でき、時間とともに「賢く」できる

| 用途（Applications） | 例 |
|---|---|
| 特定の性格・スタイル・目的を持つチャットボット | カスタマーサポート、広告文の作成 |
| LLM の学習データより**新しいデータ**での学習 | – |
| **独自データ**（proprietary data）での学習 | 過去のメールやメッセージ、カスタマーサポートの記録 |
| 特定のアプリケーション | 分類（classification）、真偽の評価 |

### Bedrock での Fine-tuning：「Custom Models」

> 参照ページ: p.26

- **Titan、Cohere、Meta** のモデルが fine-tuning 可能
- 学習データの形式：

| モデルの種類 | 学習データ | 補足 |
|---|---|---|
| **テキストモデル** | **ラベル付き**の **prompt と completion のペア** | 質問と回答でもよい。学習データは **S3** にアップロード |
| **画像モデル** | 画像の **S3 パス**と画像の説明（prompt）のペア | text-to-image または image-to-embedding モデルで使用 |

- テキストモデルの学習データ例（スライドより）：

```json
{"prompt": "What is the meaning of life?", "completion": "The meaning of life is 42."}
{"prompt": "Who was the best Dr. Who?", "completion": "Matt Smith in Series 5 was the best, and anyone who says otherwise is wrong."}
{"prompt": "Is Dr. Who better than Star Trek?", "completion": "Blasphemer! Star Trek changed the world like no other science fiction has."}
```

- 機密性の高い学習データには **VPC** と **PrivateLink** を使う
- **コストが高くなりやすい**
- できあがった「custom model」は他のモデルと同様に利用できる

### Continued Pre-Training

> 参照ページ: p.27

- fine-tuning と似ているが、**ラベルなしデータ**（unlabeled data）を使う
- モデルに慣れさせたい**テキストをそのまま与える**だけ
  - 自社のビジネス文書など
- 追加データを**モデル自体に取り込む**イメージ
  - そのため、そのデータを**プロンプトに含める必要がなくなる**
- 学習データ例（スライドより）：

```json
{"input": "Spring has sprung. "}
```

| 比較 | Fine-tuning（Custom Models） | Continued Pre-Training |
|---|---|---|
| データ | **ラベル付き**（prompt / completion） | **ラベルなし**（input テキストのみ） |
| 目的 | ユースケースへの適応 | ビジネス文書などにモデルを慣れさせる |

## Low-Rank Adaptation（LoRA）：Fine-Tuning の仕組み

> 参照ページ: p.28

### LoRA とは

> 参照ページ: p.28

```mermaid
flowchart BT
    I["Input"] --> P["Pre-trained weights<br/>事前学習済みの重み"]
    I --> F["Fine-tuned weights<br/>low rank matrices"]
    P --> E["Embeddings<br/>output"]
    F --> E
```

- **モデル全体は更新しない**。（通常は）**attention の重み**に「**low-rank matrices（低ランク行列）**」を付け加え、その部分だけを学習する
  - 「low-rank」はモデル内の行列の複雑さを指すが、試験ではそこまでの理解は不要
- **推論時**に、fine-tuning した重みが**ベースモデルに加算**される
- **ベースモデル自体は変更されない**
- **ストレージ・学習・推論のすべてで非常に効率的**
- モデルの上に追加する「**adapter layer**」とは**異なる**

| 項目 | LoRA |
|---|---|
| 更新対象 | 追加した low-rank matrices のみ（通常 attention weights に付与） |
| ベースモデル | 変更されない |
| 推論時 | fine-tuned weights をベースモデルに加算 |
| 効率 | ストレージ・学習・推論で効率的 |
| adapter layer との違い | adapter layer はモデルの上に追加する層。LoRA はそれとは別物 |
