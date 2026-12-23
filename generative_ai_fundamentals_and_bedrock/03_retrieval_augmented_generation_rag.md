# 検索拡張生成（RAG）：ベクトルストア・Knowledge Bases・チャンキング・評価

> 参照ページ: p.29–51

## 検索拡張生成（Retrieval-Augmented Generation, RAG）

> 参照ページ: p.29–31

### RAG とは

> 参照ページ: p.29

- LLM にとっての「**持ち込み可の試験（open-book exam）**」のようなもの
- LLM だけに頼らず、**外部のデータベースに問い合わせて答えを取得**する
- 取得した答えを **LLM へのプロンプトに組み込んで**処理させる
  - または、**tools や functions** を使って検索を LLM に組み込む（もう少し体系的な方法）

```mermaid
flowchart LR
    Q["質問<br/>大統領は昨日の演説で何と言った？"] --> R["RAG<br/>（スライドではイラスト）"]
    R <--> DB[("ベクトル？<br/>データベース")]
    R --> P["拡張されたプロンプト<br/>質問 + 次のニュース記事の本文を考慮して回答せよ: 昨夜、大統領は…"]
```

### RAG のメリットとデメリット

> 参照ページ: p.30

| メリット（Pros） | デメリット（Cons） |
|---|---|
| 新しい情報・独自情報を生成 AI に取り込む方法として、fine-tuning より**速く安い** | 世界一複雑な検索エンジンを作ったことになる |
| 情報の更新は**データベースを更新するだけ** | データを組み込む**プロンプトテンプレートに非常に敏感** |
| ベクトルストアによる**セマンティック検索**（semantic search）を活用できる | **非決定的（Non-deterministic）** |
| モデルが学習していない内容を聞かれたときの**ハルシネーション（hallucination）を防げる** | **それでもハルシネーションは起こりうる** |
| 上司が「AI 検索」を求めたら、簡単に提供できる | 取得する情報の**関連性（relevancy）に非常に敏感** |
| 技術的には、このデータでモデルを「**学習」させているわけではない** | – |

### RAG の例：Jeopardy! で勝つ

> 参照ページ: p.31

```mermaid
flowchart LR
    Q["質問<br/>In 1986, Mexico scored as the first country to host this international sports competition twice."] --> QE["Query Encoder"]
    subgraph R["Retriever"]
        QE --> DB[("Jeopardy! の<br/>問題データベース")]
        DB --> D["Document × 複数"]
    end
    D --> G["Generator"]
    G --> A["The World Cup"]
```

- 要するに、**外部データベースから得た回答候補を Generator に渡している**

## ベクトルストアとセマンティック検索（Vector Stores and Semantic Search）

> 参照ページ: p.32–35

### RAG 用データベース（Knowledge Base のデータストア）の選択

> 参照ページ: p.32

- 取得するデータの種類に合ったデータベースを使えばよい

| データベース | 用途 |
|---|---|
| **グラフデータベース**（例：Neo4j） | 商品レコメンドや、アイテム間の関係の取得 |
| **OpenSearch** など | 従来型のテキスト検索（**TF/IDF**） |
| **ベクトルデータベース** | RAG の例のほぼすべてで使われている |

- **Elasticsearch / OpenSearch はベクトル DB としても機能する**
- スライドの例：自然文の質問を構造化された条件に変換する

| 質問 | 抽出された条件 |
|---|---|
| Which pink items are suitable for children? | `color: pink`, `age_group: children` |
| Help me find gardening gear that is waterproof | `category: gardening gear`, `characteristic: waterproof` |
| I'm looking for a bench with dimensions 100x50 for my living room | `measurement: 100x50`, `category: home decoration` |

### 埋め込み（Embeddings）

> 参照ページ: p.33

- **embedding** は、データに対応付けられた**大きなベクトル**
- **多次元空間上の点**と考える（通常は**数百〜数千次元**）
- **似ているもの同士が空間上で近くなる**ように計算される
- **embedding 用のベースモデル**（例：Titan）を使って大量に計算できる

### ベクトルデータベース

> 参照ページ: p.34

- embedding はベクトルなので、**ベクトルデータベース**に保存する
- データと、計算した embedding ベクトルを**一緒に保存**するだけ
- ML 用に既に持っている embedding も活用できる

```mermaid
flowchart LR
    A["検索したいものの<br/>embedding ベクトルを計算"] --> B["ベクトル DB で<br/>そのベクトルに近い項目を検索"]
    B --> C["最も類似した上位 N 件を取得<br/>K-Nearest Neighbor"]
```

※ スライドの文章から作成した図（スライドに図はありません）

- この検索方式を「**ベクトル検索（Vector search）**」と呼ぶ

| 種類 | 例 |
|---|---|
| 既存 DB にベクトル検索をさせる | OpenSearch / Elasticsearch、SQL、**Neptune**、Redis、MongoDB、Cassandra |
| ベクトル専用 DB（商用） | Pinecone、Weaviate |
| ベクトル専用 DB（オープンソース） | Chroma、Marqo、Vespa、Qdrant、LanceDB、Milvus、vectordb |

### ベクトル DB を使った RAG の例：Star Trek の Data を再現する

> 参照ページ: p.35

```mermaid
flowchart LR
    Q["Data, tell me about<br/>your daughter Lal."] --> E["embedding<br/>ベクトルを計算"]
    E --> V[("Data の台詞の<br/>Vectordb")]
    V --> S["類似した台詞"]
    S --> P["プロンプト + 質問 + 関連データ"]
    Q --> P
```

- 最終的なプロンプト（要旨）：「あなたは Star Trek の Commander Data です。以下の Data の関連台詞を考慮して、"Data, tell me about your daughter Lal" という質問に Data ならどう答えるか」

## Bedrock Knowledge Bases

> 参照ページ: p.36–38

### Bedrock での RAG：Knowledge Bases

> 参照ページ: p.36

![Bedrock Knowledge Bases の構成：ドキュメント → Amazon Bedrock（Embedding model）→ Amazon OpenSearch Service（Vector store）⇄ Amazon Bedrock（RAG or agent system）（スライド p.36）](images/03_p36_knowledge_bases_architecture.png)

- 自分のドキュメントや構造化データ（**S3** 経由、場合によっては **JSON schema** 付き）を Bedrock の「**Knowledge Bases**」にアップロードできる
  - その他のデータソース：**web crawler、Confluence、Salesforce、SharePoint**
- **embedding モデルが必須**
  - そのモデルへの **Model Access** を取得している必要がある
  - 現在は **Cohere** または **Amazon Titan**
  - **ベクトルの次元数（vector dimension）を制御**できる
- **何らかのベクトルストアも必須**

| ベクトルストア | 補足 |
|---|---|
| **Serverless OpenSearch** | 開発用に**デフォルト**で使われることがある |
| **MemoryDB** | ベクトル機能が追加された |
| Aurora、MongoDB Atlas、Pinecone、Redis Enterprise Cloud | その他の選択肢 |

- データの「**チャンキング（chunking）**」を制御できる
  - 1 つのベクトルが何トークン分を表すか

### Knowledge Bases の使い方

> 参照ページ: p.37

![Knowledge Bases の利用フロー：User query → Amazon OpenSearch Service（Semantic search）→ Context → Augmented query → Amazon Bedrock model → Response（スライド p.37）](images/03_p37_using_knowledge_bases_flow.png)

- 「**Chat with your document**」
  - 基本的には**自動化された RAG**
- **アプリケーションに直接統合**できる
- **エージェントに組み込む**こともできる
  - 「**Agentic RAG**」

### ハンズオン：Knowledge Base の作成

> 参照ページ: p.38

- Knowledge Base は**ベクトルストア**（vector store）の別名とも言える
- ハンズオンでは講師が書いた書籍のテキストを使う

## Pre-Retrieval とチャンキング戦略（Pre-Retrieval and Chunking Strategies）

> 参照ページ: p.39–41

### RAG の「R」を分解する

> 参照ページ: p.39

```mermaid
flowchart LR
    Q(["Query"]) --> PR["Pre-retrieval"]
    D[("Data")] -->|"indexing"| PR
    PR --> R["Retrieval"]
    R --> PO["Post-Retrieval"]
    PO --> AG["Augment, Generate"]
    AG --> RES(["Response"])
```

| フェーズ | 内容 |
|---|---|
| **Pre-Retrieval（検索前）** | **Indexing**（**粒度 / チャンキング（Granularity / chunking）**、**データ抽出（Data extraction）**）、**Query Rewriting** |
| **Retrieval（検索）** | – |
| **Post-Retrieval（検索後）** | – |

### Pre-Retrieval

> 参照ページ: p.40

- **データベースに何を保存すべきか？**
- **データの粒度（granularity）が重要**
- 例（Star Trek の Data の台詞）：Data の台詞をひとまとまりで保存？ 1 文ずつ？ 固定長のテキストブロック？ そもそもなぜ Data の台詞だけ？
  - それらの台詞の**要約**を保存するのもあり
  - これにも **LLM を使える**
- 保存前にデータを分割する処理を **チャンキング（CHUNKING）** と呼ぶ

```mermaid
flowchart TB
    A["元データ<br/>Data の台詞のまとまり"] --> B["チャンキング"]
    B --> C1["チャンク 1"]
    B --> C2["チャンク 2"]
    B --> C3["チャンク …"]
```

### チャンキングの詳細

> 参照ページ: p.41

- LLM が**処理できる量を超える情報を渡さない**ようにする
- **1 つのコンテキストで使えるトークン数の上限内**に収める
  - ただしこの上限はどんどん大きくなっている
- **セマンティックチャンキング（Semantic Chunking）**
  - 各チャンクが**意味的に独立した情報**を含むようにする

| 方式 | 例 / 補足 |
|---|---|
| Embedding ベース | LlamaIndex / Langchain |
| モデルベース | BERT |
| **LLM ベース** | LLM にセマンティックチャンキングを指示する。**コストが高い** |

- チャンキング用 LLM プロンプトの例（論文「Dense Retrieval: What Retrieval Granularity Should We Use?」より。LlamaIndex でも使用）の要旨：
  1. 複文を単文に分割する（可能な限り元の表現を維持）
  2. 説明情報を伴う固有表現は、その情報を独立した命題（proposition）に分ける
  3. 名詞や文に修飾語を補い、代名詞（it, he, she, they, this, that）を指示対象の正式名に置き換えて、文脈なしで解釈できるようにする
  4. 結果を JSON 形式の文字列リストで出力する

## Bedrock でのチャンキング戦略の管理（Managing Chunking Strategies with Bedrock）

> 参照ページ: p.42–44

```mermaid
mindmap
  root((Bedrock のチャンキング))
    Standard
      Fixed Size
      Default 300 tokens
      No chunking
    Hierarchical
      親チャンク / 子チャンク
    Semantic
      FM が意味で分割
```

※ スライドの文章から作成した図（スライドに図はありません）

### Standard チャンキング

> 参照ページ: p.42

| 方式 | 内容 |
|---|---|
| **Fixed Size（固定サイズ）** | **チャンクあたりのトークン数**と**オーバーラップ率**（overlap percentage）を指定 |
| **Default** | **チャンクあたり 300 トークン**。**文の境界を尊重**する（各チャンク内で完全な文を保持） |
| **No chunking** | **各ドキュメントが 1 チャンク**。自分でデータを前処理して、ドキュメントごとに好きなように「チャンク化」できる |

- 例：「Space, the final frontier. These are the voyages of the Starship Enterprise.」をチャンクサイズ 5、オーバーラップ 20% で固定チャンキング

```mermaid
flowchart TB
    A["Space, the final frontier. These are the voyages of the Starship Enterprise."] --> B["Space, the final frontier. These"]
    A --> C["These are the voyages of"]
    A --> D["of the Starship Enterprise."]
```

### Hierarchical チャンキング（階層型）

> 参照ページ: p.43

- **親チャンク / 子チャンクの入れ子構造**
- **最初の検索は子チャンクにヒット**する
  - その後、必要に応じて**親チャンクに置き換え**て、より多くのコンテキストを得る
- 狙い：**小さな embedding で検索精度（precision）を高め**、**親チャンクで網羅性（comprehensiveness）を取り戻す**
- 例：親チャンクサイズ 6、子チャンクサイズ 3、オーバーラップ 1（この例では 1 トークン = 1 単語と仮定しているが、必ずしもそうではない）

```mermaid
flowchart TB
    R["Space, the final frontier. These are the voyages of the Starship Enterprise."] --> P1["親: Space, the final frontier. These are"]
    R --> P2["親: Are the voyages of the Starship"]
    R --> P3["親: …"]
    P1 --> C1["子: Space, the final"]
    P1 --> C2["子: final frontier. These"]
    P1 --> C3["子: These are"]
```

### Semantic チャンキング（意味ベース）

> 参照ページ: p.44

- **基盤モデル（FM）を呼び出し**、文や固定サイズではなく「**意味的な内容（semantic content）**」に基づいてチャンクを分割する
- 指定するパラメータ：

| パラメータ | 意味 |
|---|---|
| **Maximum tokens** | 最大トークン数（文の境界を尊重） |
| **Buffer size** | embedding 時に各文について考慮する**前後の文の数**。例：buffer size 1 → 3 文。**大きすぎる = ノイズ混入**、**小さすぎる = 重要な文脈が欠落**（ただしより正確） |
| **Breakpoint percentile threshold** | チャンクがどれだけ「意味的に類似」している必要があるか。**高いほど**、区別しやすいチャンクに、数は少なく、サイズは大きくなる |

- **コストがかかる**：分割に使う**基盤モデルの料金が課金**される
- 例：「Space, the final frontier. These are the voyages of the Starship Enterprise.」は同じ考えの一部なので、最大トークン数内であれば 1 つのチャンクのまま保たれるだろう

### 比較まとめ

> 参照ページ: p.42–44

| 方式 | 特徴 | コスト |
|---|---|---|
| Fixed Size | トークン数とオーバーラップ率を指定 | – |
| Default | 300 トークン、文の境界を尊重 | – |
| No chunking | 1 ドキュメント = 1 チャンク、独自の前処理が可能 | – |
| Hierarchical | 子で精度、親で網羅性 | – |
| Semantic | FM が意味内容で分割 | **FM の料金が発生** |

## ベクトルストアと Embeddings の最適化（Optimizing your Vector Store and Embeddings）

> 参照ページ: p.45–48

### Embeddings の最適化

> 参照ページ: p.45

- **ベクトルサイズを小さくする**のはコスト削減の良い方法
  - ここで言うのは**ベクトルサイズ**であり、チャンクサイズではない
  - **ベクトルが小さい = チャンクあたりの次元数が少ない = コストが低い**
  - ただし**検索性能とのトレードオフ**がある
- **Amazon Titan はデフォルトで 1024 以上の次元**
  - 必要以上かもしれない
  - **次元数とドメインへの適合性のバランス**を取る
    - 検索したい意味概念は本当にそこまで複雑か？

### Sparse と Dense の Embeddings

> 参照ページ: p.46

| 種類 | 特徴 |
|---|---|
| **Sparse（疎）** | 大きなベクトルで、**ほとんどが空**。例：**one-hot encoding** |
| **Dense（密）** | 小さなベクトルで、**より多くの意味情報**を含む。**一般的に使われるのはこちら** |

- 例（スライドの表）：

| Sparse vectors | Chicken | Squid | Lemur | Bonobo | Ameoba |
|---|---|---|---|---|---|
| Chicken | 1 | 0 | 0 | 0 | 0 |
| Bonobo | 0 | 0 | 0 | 1 | 0 |

| Dense vectors | Dim0 | Dim1 | Dim2 | Dim3 | Dim4 |
|---|---|---|---|---|---|
| Chicken | 0.43 | 0.2423 | 0.542 | 0.123 | 0.532 |
| Bonobo | 0.24 | 0.34 | 0.53 | 0.632 | 0.23 |

- **トレードオフ**がある
  - **Sparse** ベクトルは**類似度係数（similarity factor）が大きく**なる
  - **Dense** ベクトルは**効率的**（メモリ面でも全般的にも）
  - 古典的な AI システムには sparse ベクトルを圧縮する方法がある
- **similarity factor とは？**
  - 2 つのベクトルがどれだけ近いかの尺度
  - よく使われるのは **コサイン類似度（cosine similarity）**
  - コサインは 2 つのベクトル間の**角度**に関係し、なめらかな性質を持つ

### メタデータによる検索の最適化

> 参照ページ: p.47

- ベクトル DB には、ベクトルとチャンクの生テキスト**以外も保存**できる
  - **Bedrock Knowledge Bases** は、特定の列を**コンテンツとメタデータに分けて扱える**
  - **metadata.json** ファイルを渡して、どれが何かを指定する
  - これにより、メタデータ（作成日など）は**チャンク分割されず**、しかし**取得はできる**
- トピックやドキュメント内のセクションなどの**メタデータタグ**を付けると、**検索の改善**にも使える
  - メタデータに対する**関連度スコアリングをランキングに利用**できる
- その他のメタデータ例：**ドキュメント ID、カテゴリ、アクセス制御、データリネージ（data lineage）、追加コンテキスト**
- 例（スライドより）：

```json
{
  "section": "introduction",
  "topic": "biology",
  "keywords": ["chicken", "domesticated", "bird", "meat", "eggs"]
}
```

### Knowledge Base を最新に保つ

> 参照ページ: p.48

![KB を最新に保つ：Amazon S3 →（Event trigger?）→ AWS Lambda →（StartIngestionJob）→ Amazon Bedrock（スライド p.48）](images/03_p48_kb_sync_s3_lambda_bedrock.png)

- **新規・変更されたコンテンツ**で **Lambda 関数をトリガー**できる
- Lambda 関数が**新しい embeddings を生成**する
- 効率化のため**バッチで生成**する
  - 変更のたびに同期するのではなく、**スケジュールで同期**するのもあり

## RAG のパフォーマンス評価（Evaluating RAG Performance）

> 参照ページ: p.49–51

### RAG システムの測定

> 参照ページ: p.49

```mermaid
flowchart TB
    Q["Query"] ---|"Answer Relevance"| R["Response"]
    Q ---|"Context Relevance"| C["Context"]
    R ---|"Groundedness"| C
```

- 測定できないものは改善しにくい
- Bedrock には **RAG 評価ジョブ（RAG evaluation jobs）** があり、次を測定できる：

| 指標                                  | 意味                          |
| ----------------------------------- | --------------------------- |
| **Correctness**                     | 質問への回答の正確さ                  |
| **Completeness**                    | 完全性                         |
| **Helpfulness**                     | 有用性                         |
| **Logical coherence**               | 論理的一貫性                      |
| **Faithfulness**                    | 回答が**取得したテキストとどれだけ整合**しているか |
| **Citation precision and coverage** | 引用の精度と網羅性                   |
| **Harmfulness, Stereotyping**       | 有害性、ステレオタイプ                 |
| **Refusal**                         | 回答時に**はぐらかしていないか**          |

### 主観的に聞こえる？：ground truth と LLM as a judge

> 参照ページ: p.50

```mermaid
flowchart TB
    PD[("Prompt Dataset")] --> P["Prompts"]
    PD --> M["評価指標を定義する<br/>プロンプト"]
    PD --> REF["Reference Responses<br/>& Contexts"]
    P --> RAG["RAG System"]
    RAG --> CR["Contexts, Responses"]
    CR --> J["Evaluator judge Model"]
    M --> J
    REF --> J
    J --> S["Scores"]
```

- 良い回答とみなすものの「**ground truth（正解データ）**」を提供する必要がある
- 評価用の**プロンプトデータセット**（JSON）を提供する
  - **プロンプト**と「**reference responses（参照回答）**」の両方を含む
  - オプションで、Knowledge Base から取得されるべき理想的な ground truth として「**reference contexts（参照コンテキスト）**」も提供できる
- **LLM as a judge！**
  - 具体的な指標は、**別のモデル（Llama、Claude、Nova、Mistral）へのプロンプト内で定義**される
  - モデルによってスコアの付け方は異なる
    - 詳細はドキュメント化されているが、**試験では具体的な内容は重要ではない**

### 例：Nova Pro 用の「Context relevance」プロンプト

> 参照ページ: p.51

- **暗記不要**。仕組みを分かりやすくするための例
- プロンプトの要旨：
  - 質問とパッセージ（passage）が与えられ、パッセージが質問に適切に答えるための**必要な情報を含むか**を評価する
  - 評価は 3 段階：

| 評価 | 意味 |
|---|---|
| No | パッセージは明らかに質問と無関係 |
| Maybe | 明らかに無関係とも、明らかに関連するとも言えない |
| Yes | パッセージは明らかに質問と関連する |

- プロンプト内のプレースホルダー：`{{prompt}}`（質問）、`{{context}}`（パッセージ）
