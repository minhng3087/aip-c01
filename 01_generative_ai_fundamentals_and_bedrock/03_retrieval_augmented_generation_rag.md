# 検索拡張生成（RAG）：ベクトルストア・Knowledge Bases・チャンキング・評価

> 参照ページ: p.29–51

## 検索拡張生成（Retrieval-Augmented Generation, RAG）

> 参照ページ: p.29–31

### RAG とは

> 参照ページ: p.29

```mermaid
flowchart LR
    Q["質問<br/>大統領は昨日の演説で何と言った？"] --> R["RAG<br/>（スライドではイラスト）"]
    R <--> DB[("ベクトル？<br/>データベース")]
    R --> P["拡張されたプロンプト<br/>質問 + 次のニュース記事の本文を考慮して回答せよ: 昨夜、大統領は…"]
```

| 観点 | 内容 |
|---|---|
| **例えると** | LLM にとっての「**持ち込み可の試験（open-book exam）**」のようなもの |
| **答えの取得** | LLM に頼る代わりに、何らかの**外部のデータベースに問い合わせて答えを取得**する |
| **答えの利用** | 取得した答えを **LLM へのプロンプトに組み込んで**処理させる |
| **組み込みの別の方法** | **tools や functions** を使って検索を LLM に組み込む（もう少し体系的な方法） |

### RAG のメリットとデメリット

> 参照ページ: p.30

| メリット（Pros） | デメリット（Cons） |
|---|---|
| 新しい情報・独自情報を生成 AI に取り込む方法として、fine-tuning より**速く安い** | 世界一「複雑すぎる」検索エンジンを作ったことになる |
| 情報の更新は**データベースを更新するだけ** | データを組み込む**プロンプトテンプレートに非常に敏感** |
| ベクトルストアによる**セマンティック検索**（semantic search）を活用できる | **非決定的（Non-deterministic）** |
| モデルが学習していない内容を聞かれたときの**ハルシネーション（hallucination）を防げる** | **それでもハルシネーションは起こりうる** |
| 上司が「AI 検索」を求めたら、簡単に提供できる | 取得する情報の**関連性（relevancy）に非常に敏感** |
| 技術的には、このデータでモデルを「**学習」させているわけではない** | – |

### RAG の例：Jeopardy! で勝つ

> 参照ページ: p.31

```mermaid
flowchart TB
    Q["質問<br/>In 1986, Mexico scored as the first country to host this international sports competition twice."] --> QE["Query Encoder"]
    subgraph R["Retriever"]
        QE --> DB[("Jeopardy! の<br/>問題データベース")]
        DB --> D["Document × 複数"]
    end
    D --> G["Generator"]
    G --> A["The World Cup"]
```

※ スライドの図には矢印がないため、並び順から矢印を補った図

- 要するに、**外部データベースから得た回答候補を Generator に渡している**

## ベクトルストアとセマンティック検索（Vector Stores and Semantic Search）

> 参照ページ: p.32–35

### RAG 用データベース（Knowledge Base のデータストア）の選択

> 参照ページ: p.32

- 取得するデータの種類に合ったデータベースを使えばよい

| データベース | 用途 / 補足 |
|---|---|
| **グラフデータベース**（例：Neo4j） | 商品レコメンドや、アイテム間の関係の取得 |
| **OpenSearch** など | 従来型のテキスト検索（**TF/IDF**） |
| **ベクトルデータベース** | ただし、見かける RAG の例の**ほぼすべて**がこれを使っている |

- **Elasticsearch / OpenSearch はベクトル DB としても機能する**
- スライドの例：自然文の質問を構造化された条件に変換する

| 質問 | 抽出された条件 |
|---|---|
| Which pink items are suitable for children? | `color: pink`, `age_group: children` |
| Help me find gardening gear that is waterproof | `category: gardening gear`, `characteristic: waterproof` |
| I'm looking for a bench with dimensions 100x50 for my living room | `measurement: 100x50`, `category: home decoration` |

### 埋め込み（Embeddings）

> 参照ページ: p.33

```mermaid
flowchart TB
    subgraph S["多次元空間"]
        subgraph G1["互いに近い"]
            A["The starship<br/>Enterprise"]
            B["Spaceballs"]
            C["The Orville"]
        end
        subgraph G2["互いに近い（上のグループからは遠い）"]
            D["potato"]
            E["rhubarb"]
        end
    end
    G1 ~~~ G2
```

| 観点 | 内容 |
|---|---|
| **embedding とは** | データに対応付けられた、ただの**大きなベクトル** |
| **捉え方** | **多次元空間上の点**と考える（通常は**数百〜数千次元**） |
| **計算の性質** | **似ているもの同士が空間上で近くなる**ように計算される |
| **計算方法** | **embedding 用のベースモデル**（例：Titan）を使って大量に計算できる |

### ベクトルデータベース

> 参照ページ: p.34

```mermaid
flowchart LR
    A["検索したいものの<br/>embedding ベクトルを計算"] --> B["ベクトル DB で<br/>そのベクトルに近い上位の項目を検索"]
    B --> C["最も類似した上位 N 件を取得<br/>K-Nearest Neighbor"]
```

※ スライドの文章から作成した図（スライドの図は「埋め込み（Embeddings）」の図と同じ）

| 観点 | 内容 |
|---|---|
| **保存先** | embedding はベクトルなので、**ベクトルデータベース**に保存する |
| **保存するもの** | データと、計算した embedding ベクトルを**一緒に保存**するだけ |
| **既存資産の活用** | ML 用に既に持っている embedding があれば活用できる |
| **検索方式の名前** | 「**ベクトル検索（Vector search）**」 |

| 種類 | 例 |
|---|---|
| 既存 DB にベクトル検索をさせる | OpenSearch / Elasticsearch、SQL、**Neptune**、Redis、MongoDB、Cassandra |
| ベクトル専用 DB（商用） | Pinecone、Weaviate |
| ベクトル専用 DB（オープンソース） | Chroma、Marqo、Vespa、Qdrant、LanceDB、Milvus、vectordb |

### ベクトル DB を使った RAG の例：Star Trek の Data を再現する

> 参照ページ: p.35

```mermaid
flowchart TB
    Q["Data, tell me about<br/>your daughter Lal."] --> E["embedding<br/>ベクトルを計算"]
    E --> V[("Data の台詞の<br/>Vectordb")]
    V --> S["類似した台詞"]
    S --> P["プロンプト + 質問 + 関連データ"]
    Q --> P
```

※ スライドの図には矢印がないため、並び順と「Prompt + query + relevant data」の記載から矢印を補った図

- 最終的なプロンプト（要旨）：「あなたは Star Trek の Commander Data です。以下の Data の関連台詞を考慮して、"Data, tell me about your daughter Lal" という質問に Data ならどう答えるか」

## Bedrock Knowledge Bases

> 参照ページ: p.36–38

### Bedrock での RAG：Knowledge Bases

> 参照ページ: p.36

![Bedrock Knowledge Bases の構成：ドキュメント → Amazon Bedrock（Embedding model）→ Amazon OpenSearch Service（Vector store）⇄ Amazon Bedrock（RAG or agent system）（スライド p.36）](images/03_p36_knowledge_bases_architecture.png)

| 観点 | 内容 |
|---|---|
| **取り込むデータ** | 自分のドキュメントや構造化データを Bedrock の「**Knowledge Bases**」にアップロードできる（**S3** 経由、場合によっては **JSON schema** 付き） |
| **その他のデータソース** | **web crawler、Confluence、Salesforce、SharePoint** |
| **embedding モデル** | **必須**。そのモデルへの **Model Access** を取得している必要がある。現在は **Cohere** または **Amazon Titan** |
| **embedding モデル：ベクトルの次元数（vector dimension）** | **制御**できる |
| **ベクトルストア** | **何らかのものが必須**（選択肢は下の表） |
| **ベクトルストア：チャンキング（chunking）** | データの分割を制御できる（1 つのベクトルが何トークン分を表すか） |

| ベクトルストア | 補足 |
|---|---|
| **Serverless OpenSearch** | 開発用に**デフォルト**で使われることがある |
| **MemoryDB** | ベクトル機能が追加された |
| Aurora、MongoDB Atlas、Pinecone、Redis Enterprise Cloud | その他の選択肢 |

### Knowledge Bases の使い方

> 参照ページ: p.37

![Knowledge Bases の利用フロー：User query → Amazon OpenSearch Service（Semantic search）→ Context → Augmented query → Amazon Bedrock model → Response（スライド p.37）](images/03_p37_using_knowledge_bases_flow.png)

| 使い方 | 補足 |
|---|---|
| 「**Chat with your document**」 | 基本的には**自動化された RAG** |
| **アプリケーションに直接統合**する | – |
| **エージェントに組み込む** | 「**Agentic RAG**」 |

### ハンズオン：Knowledge Base の作成

> 参照ページ: p.38

- Knowledge Base は**ベクトルストア**（vector store）の別名とも言える
- ハンズオンでは講師が書いた書籍のテキストを使う

## Pre-Retrieval とチャンキング戦略（Pre-Retrieval and Chunking Strategies）

> 参照ページ: p.39–41

### RAG の「R」を分解する

> 参照ページ: p.39

```mermaid
flowchart TB
    subgraph PR["Pre-retrieval"]
        Q(["Query"])
        D[("Data")]
    end
    Q --> R["Retrieval"]
    D -->|"indexing"| R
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

```mermaid
flowchart TB
    A["元データ：Data の台詞のまとまり"] -->|"チャンキング"| C["分割後のチャンク"]
    C --> C1["I cannot become nervous."]
    C --> C2["However, I do sense a certain...<br/>anticipation regarding my role<br/>in the wedding."]
    C --> C3["All systems normal, sir."]
    C --> C4["Sickbay reported that<br/>Lieutenant Juarez went into labor<br/>at zero four hundred hours."]
    C --> C5["We remain on station awaiting<br/>the arrival of the starship Zhukov<br/>and guest quarters have been<br/>prepared for Ambassador T'Pel."]
```

| 観点 | 内容 |
|---|---|
| **チャンキング（CHUNKING）** | **保存前にデータを分割する処理** |
| **考えるべきこと** | **データベースに何を保存すべきか？** **データの粒度（granularity）が重要** |
| **粒度の例（Star Trek の Data の台詞）** | 台詞のまとまりごと？ 1 文ずつ？ 固定長のテキストブロック？ そもそもなぜ Data の台詞だけ？ |
| **要約を保存する** | それらの台詞の**要約**を保存するのもあり。これにも **LLM を使える** |

### チャンキングの詳細

> 参照ページ: p.41

| 観点 | 内容 |
|---|---|
| **情報量** | LLM が**処理できる量を超える情報を渡さない**ようにする |
| **トークン数** | **1 つのコンテキストで使えるトークン数の上限内**に収める。ただしこの上限はどんどん大きくなっている |
| **セマンティックチャンキング（Semantic Chunking）** | 各チャンクが**意味的に独立した情報**を含むようにする |

| セマンティックチャンキングの方式 | 例 / 補足 |
|---|---|
| Embedding ベース | LlamaIndex / Langchain |
| モデルベース | BERT |
| **LLM ベース** | 基本的には、LLM にセマンティックチャンキングを指示するだけ。**コストが高い** |

- チャンキング用 LLM プロンプトの例の要旨（論文「Dense Retrieval: What Retrieval Granularity Should We Use?」Chen/Wang/Chen/Yu/Ma/Zhao/Zhang/Yu 著より。LlamaIndex でも使用）：内容を、文脈なしでも解釈できる明確で単純な命題（proposition）に分解させる

| 手順 | プロンプトの指示 |
|---|---|
| 1 | 複文を単文に分割する（可能な限り元の表現を維持） |
| 2 | 説明情報を伴う固有表現は、その情報を独立した命題に分ける |
| 3 | 名詞や文に必要な修飾語を補い、代名詞（it, he, she, they, this, that）を指示対象の正式名に置き換えて、文脈から切り離す |
| 4 | 結果を JSON 形式の文字列リストで出力する |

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

※ スライドの文章から作成した図（p.42・p.43 の図は以下の各項目に掲載、p.44 の図の例は表に記載）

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

```mermaid
flowchart TB
    R["Space, the final frontier. These are the voyages of the Starship Enterprise."] --> P1["親: Space, the final frontier. These are"]
    R --> P2["親: Are the voyages of the Starship"]
    R --> P3["親: …"]
    P1 --> C1["子: Space, the final"]
    P1 --> C2["子: final frontier. These"]
    P1 --> C3["子: These are"]
```

| 観点 | 内容 |
|---|---|
| **構造** | **親チャンク / 子チャンクの入れ子構造** |
| **検索の流れ** | **最初の検索は子チャンクにヒット**する。その後、適切な場合は**親チャンクに置き換え**て、より多くのコンテキストを得る |
| **狙い** | **小さな embedding で検索精度（precision）を高め**、**親チャンクで網羅性（comprehensiveness）を取り戻す** |
| **図の例の設定** | 親チャンクサイズ 6、子チャンクサイズ 3、オーバーラップ 1（この例では 1 トークン = 1 単語と仮定しているが、必ずしもそうではない） |

### Semantic チャンキング（意味ベース）

> 参照ページ: p.44

| 観点 | 内容 |
|---|---|
| **分割の仕組み** | **基盤モデル（FM）を呼び出し**、文や固定チャンクサイズなどだけでなく「**意味的な内容（semantic content）**」に基づいてチャンクを分割する |
| **料金** | **コストがかかる**：分割に使う**基盤モデルの料金が課金**される |
| **例** | 「Space, the final frontier. These are the voyages of the Starship Enterprise.」はすべて同じ考えの一部なので、最大トークン数内であれば、おそらく 1 つのチャンクのまま保たれる |

| 指定するパラメータ | 意味 |
|---|---|
| **Maximum tokens** | 最大トークン数（文の境界を尊重） |
| **Buffer size** | embedding 時に各文について考慮する**前後の文の数**。例：buffer size 1 → 3 文。**大きすぎる = ノイズ混入**、**小さすぎる = 重要な文脈が欠落**（ただしより正確） |
| **Breakpoint percentile threshold** | チャンクがどれだけ「意味的に類似」している必要があるか。**高いほど**、チャンクは区別しやすくなり、数は少なく、サイズは大きくなる |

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

| 観点 | 内容 |
|---|---|
| **コスト削減** | **ベクトルサイズを小さくする**のは良い方法。ここで言うのは**ベクトルサイズ**であり、チャンクサイズではない |
| **理由** | **ベクトルが小さい = チャンクあたりの次元数が少ない = コストが低い** |
| **注意点** | **検索性能とのトレードオフ**がある |
| **Amazon Titan の次元数** | **デフォルトで 1024 以上**。必要以上かもしれない |
| **次元数の決め方** | **次元数とドメインへの適合性のバランス**を取る。検索したい意味概念は本当にそこまで複雑か？ |

### Sparse と Dense の Embeddings

> 参照ページ: p.46

| 観点 | Sparse（疎） | Dense（密） |
|---|---|---|
| **特徴** | 大きなベクトルで、**ほとんどが空** | より小さなベクトルで、**より多くの意味情報**を含む |
| **例** | **one-hot encoding** | – |
| **利用** | – | **一般的に使われるのはこちら** |
| **トレードオフ** | **類似度係数（similarity factor）がより大きく**なる | **より効率的**（メモリ面でも全般的にも） |
| **補足** | 古典的な AI システムには sparse ベクトルを圧縮する方法がある | – |

| similarity factor の観点 | 内容 |
|---|---|
| **意味** | 2 つのベクトルがどれだけ近いかの尺度 |
| **よく使われるもの** | **コサイン類似度（cosine similarity）** |
| **コサインの性質** | 2 つのベクトル間の**角度**に関係し、なめらかな性質を持つ |

- Sparse vectors の例（1 行が 1 つのベクトル）：

| Chicken | Squid | Lemur | Bonobo | Ameoba |
|---|---|---|---|---|
| 1 | 0 | 0 | 0 | 0 |
| 0 | 0 | 0 | 1 | 0 |

- Dense vectors の例：

| Dense vectors | Dim0 | Dim1 | Dim2 | Dim3 | Dim4 |
|---|---|---|---|---|---|
| Chicken | 0.43 | 0.2423 | 0.542 | 0.123 | 0.532 |
| Bonobo | 0.24 | 0.34 | 0.53 | 0.632 | 0.23 |

### メタデータによる検索の最適化

> 参照ページ: p.47

| 観点 | 内容 |
|---|---|
| **保存できるもの** | ベクトル DB には、ベクトルとチャンクの生テキスト**以外も保存**できる |
| **Bedrock Knowledge Bases での扱い** | 特定の列を**コンテンツとメタデータに分けて扱える**。**metadata.json** ファイルを渡して、どれが何かを指定する |
| **分けることの効果** | メタデータ（作成日など）は**チャンク分割されず**、しかも**取得はできる** |
| **メタデータタグ** | トピックやドキュメント内のセクションなどのタグを付けると、**検索の改善**にも使える |
| **ランキング** | メタデータに対する**関連度スコアリングをランキングに利用**できる |
| **その他のメタデータ例** | **ドキュメント ID、カテゴリ、アクセス制御、データリネージ（data lineage）、追加コンテキスト** |

- 例（スライドより）：「A chicken is a domesticated bird commonly raised for meat and eggs.」というテキストに付けるメタデータ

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

| 観点 | 内容 |
|---|---|
| **トリガー** | **新規・変更されたコンテンツ**で **Lambda 関数をトリガー**できる |
| **Lambda 関数の処理** | **新しい embeddings を生成**できる |
| **効率化** | **バッチで生成**する。変更のたびに同期する代わりに、**スケジュールで同期**するのもあり |

## RAG のパフォーマンス評価（Evaluating RAG Performance）

> 参照ページ: p.49–51

### RAG システムの測定

> 参照ページ: p.49

```mermaid
flowchart TB
    Q["Query"] -->|"Context Relevance"| C["Context"]
    C -->|"Groundedness"| R["Response"]
    R -->|"Answer Relevance"| Q
```

- 測定できないものは改善しにくい
- Bedrock には **RAG 評価ジョブ（RAG evaluation jobs）** があり、次を測定できる：

| 指標 | 意味 |
|---|---|
| **Correctness** | 質問への回答の正確さ |
| **Completeness** | 完全性 |
| **Helpfulness** | 有用性 |
| **Logical coherence** | 論理的一貫性 |
| **Faithfulness** | 回答が**取得したテキストとどれだけ整合**しているか |
| **Citation precision and coverage** | 引用の精度と網羅性 |
| **Harmfulness, Stereotyping** | 有害性、ステレオタイプ |
| **Refusal** | 回答時に**はぐらかしていないか** |

### 主観的に聞こえる？：ground truth と LLM as a judge

> 参照ページ: p.50

```mermaid
flowchart TB
    PD[("Prompt Dataset")] --> P["Prompts"]
    PD --> REF["Reference Responses<br/>& Contexts"]
    M["評価指標を定義する<br/>プロンプト"] --> J["Evaluator judge Model"]
    P --> RAG["RAG System"]
    RAG --> CR["Contexts, Responses"]
    P --> J
    CR --> J
    REF --> J
    J --> S["Scores"]
```

| 自分で提供するもの | 内容 |
|---|---|
| **ground truth（正解データ）** | 自分が良い回答とみなすもの。**提供する必要がある** |
| **プロンプトデータセット**（JSON） | 評価用に提供する。**プロンプト**と「**reference responses（参照回答）**」の両方を含む。**オプション**で「**reference contexts（参照コンテキスト）**」（Knowledge Base から取得されるべき理想的な ground truth）も提供できる |

| LLM as a judge | 内容 |
|---|---|
| **指標の定義場所** | 具体的な指標は、**別のモデル（Llama、Claude、Nova、Mistral）へのプロンプト内で定義**される |
| **スコアの付け方** | モデルによって異なる。すべてドキュメント化されているが、**試験では具体的な内容は重要ではない** |

### 例：Nova Pro 用の「Context relevance」プロンプト

> 参照ページ: p.51

- **暗記不要**。仕組みをより分かりやすくするための例

| プロンプトの要素 | 要旨 |
|---|---|
| **役割** | 与えられた評価基準に従ってデータ品質を評価するエージェント |
| **評価すること** | 質問とパッセージ（passage）が与えられ、パッセージが質問に正しく完全に答えるための**必要な情報を含むか** |
| **プレースホルダー** | `{{prompt}}`（質問）、`{{context}}`（パッセージ） |
| **出力形式** | 先に説明、最後に答え：`Explanation: [Explanation], Answer: [Answer]` |

| 評価（Answer） | 意味 |
|---|---|
| No | パッセージは明らかに質問と無関係 |
| Maybe | 明らかに無関係とも、明らかに関連するとも言えない |
| Yes | パッセージは明らかに質問と関連する |
