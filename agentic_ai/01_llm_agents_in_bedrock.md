# Bedrock の LLM エージェント（エージェント・マルチエージェント・メモリ）

> 参照ページ: p.222–234

## Bedrock の LLM エージェント（LLM Agents in Bedrock）

> 参照ページ: p.222–226

### LLM エージェントとは

> 参照ページ: p.222

```mermaid
flowchart LR
    U["User Request"] <--> AC["Agent Core"]
    AC <--> PM["Planning Module"]
    AC <--> M["Memory"]
    AC <--> TC["Tools Core"]
    class U io
    classDef io fill:#4a86c8,stroke:#1f4e79,color:#fff
```

- LLM に**ツール（tools）を与える**仕組み
- どのツールを何の目的で使うかは **LLM の裁量**に任される
- エージェントは次の 3 つを持つ

| 要素 | 実際の中身 |
|---|---|
| **メモリ（memory）** | チャット履歴と外部データストア |
| **計画（planning module）** | 質問を「ツールで解けそうなサブ質問」に分解する方法を LLM に与えるガイダンス |
| **ツール（tools）** | リクエストに答える過程で使える機能 |

- 各ツールに紐づく**プロンプト**が、ツールの使い方を LLM に指示する
- 出典：Nvidia が説明する LLM エージェントの概念図

### より実践的な見方

> 参照ページ: p.223

```mermaid
flowchart LR
    U["User Request"] <--> L["LLM<br/>（スライドではイラスト）"]
    subgraph AG["Agent"]
        L <--> T1["ツール 1<br/>（スライドではイラスト）"]
        L <--> T2["ツール 2<br/>（スライドではイラスト）"]
        L <--> T3["ツール 3<br/>（スライドではイラスト）"]
    end
    T1 <--> W["The Outside World<br/>（より大きな環境）"]
    T2 <--> W
    T3 <--> W
    class U io
    classDef io fill:#4a86c8,stroke:#1f4e79,color:#fff
```

- 「**Tools**」は、tools API に渡される**ただの関数**
  - Bedrock では **Lambda 関数**にできる
- **プロンプト**が LLM にツールの使い方を指示する
- ツールは外部情報、retriever、他の Python モジュール、サービスなどにアクセスできる

### エージェントはどうやって使うツールを判断するか

> 参照ページ: p.224

![Agent prompt → 問題の分解 → Action Group(s)（Lambda function(s)）/ Knowledge Base(s) → Augmented prompt（スライド p.224）](images/01_p224_agent_tools_flow.png)

- まず扱う**基盤モデル（FM）**を用意する

#### Action Groups（ツールの定義）

- Bedrock では「**Action Groups**」がツールを定義する
- **プロンプト**で、いつそのツールを使うかを FM に伝える
  - 例：「Use this function to determine the current weather in a city」
- ツール（**Lambda 関数**）が受け取る**パラメータを定義**する必要がある
  - name、**description**、type、required（必須かどうか）を定義
  - **description は重要**：LLM がユーザープロンプトから必要な情報を抽出するのに使う
  - ツールに必要な情報が足りないとき、FM が**ユーザーに聞き返す**ことも許可できる
- 定義方法：**OpenAI 形式のスキーマ**、または Bedrock UI の**表**で視覚的に

#### Knowledge Bases（Agentic RAG）

- エージェントには **Knowledge Bases** を紐づけることもできる
  - ここでもプロンプトで、いつ使うかを LLM に伝える
  - 例：「Use this for answering questions about X」
- これが「**agentic RAG**」：**RAG はツールの 1 つにすぎない**

#### Code Interpreter

- オプションの「**Code Interpreter**」で、エージェントが**自分でコードを書いて**質問に答えたりチャートを作ったりできる

### Bedrock Agents のデプロイ

> 参照ページ: p.225

- 注意: 「**Bedrock Agents Classic**」は **AgentCore** に置き換えられつつある（詳細は後述）
- エージェントの「**alias**」を作成する
  - alias はデプロイされた**スナップショット**を作る

| スループット | 内容 |
|---|---|
| **On-Demand throughput（ODT）** | アカウントレベルで設定された**クォータ**の範囲でエージェントを実行 |
| **Provisioned throughput（PT）** | エージェント用に、より高いレートとトークン数を**購入**できる |

- アプリケーションからは、**alias ID** と **Agents for Amazon Bedrock Runtime Endpoint** を使って **InvokeAgent** リクエストを送る

### 例：全部を組み合わせる

> 参照ページ: p.226

- 次の要素を組み合わせたエージェントの例
  - **Knowledge Base**（講師の書籍）
  - **ツール**（Action Group：天気を調べる）
  - **Guardrails**

## マルチエージェントワークフロー（Multi-Agent Workflows）

> 参照ページ: p.227–233

### マルチエージェントシステム：Manager（Orchestrator – Workers）

> 参照ページ: p.227, p.229（p.229 は p.227 と同じ内容を「Manager」パターンとして再掲）

```mermaid
flowchart LR
    O["Orchestrator"] --> W1["Worker"]
    O --> W2["Worker"]
    O --> W3["Worker"]
    W1 --> S["Synthesizer"]
    W2 --> S
    W3 --> S
```

- 単一エージェントにツールを与えるのと似ている
  - ただし**多数のツールを同時に**使うことがある
  - 例：コーディングエージェントが大きなタスクのために、複数ファイルをさまざまな方法で操作する
- **複雑な意思決定**が必要なワークフローで効果がある
  - そうでなければ、**決定論的ワークフロー（deterministic workflows）**でシンプルに保つ
- **Orchestrator** がタスクを分解し、**worker LLM** に委任する
- **Synthesizer** が worker の結果を統合する
- 例：複数言語への同時翻訳を依頼された翻訳ツール
- 各 LLM は**それぞれ独自のツールとメモリ**を持てる

### なぜ複数エージェント（augmented LLM）を使うのか

> 参照ページ: p.228

| 理由 | 内容 |
|---|---|
| **ツールが多すぎる（Too many tools）** | 1 つのエージェントが適切なツールを選べない場合、特定ツールを持つ**専門エージェント**を複数用意した方がうまくいく |
| **ロジックが複雑（Complex logic）** | 条件分岐でプロンプトが複雑になりすぎる場合、**専門エージェントでフローを定義**した方がよい |

### Routing

> 参照ページ: p.230

```mermaid
flowchart LR
    R["Router"] --> L1["LLM"]
    L2["LLM"]
    L3["LLM"]
    L1 --> OUT["Output"]
```

- 「**router**」LLM が、多数の専門エージェントの中から**1 つだけ**を選んで呼び出す
- **単一の分類（classification）**が必要な複雑タスクで使う
  - 例：タスクに必要なモデルの大きさ
  - 例：受け付けたカスタマーサービス問い合わせの種類

### Parallelization

> 参照ページ: p.231

```mermaid
flowchart LR
    I["Input"] --> W1["Worker"]
    I --> W2["Worker"]
    I --> W3["Worker"]
    W1 --> A["Aggregator"]
    W2 --> A
    W3 --> A
```

- Orchestrator とよく似ているが、**複雑なオーケストレーションはない**

| 種類 | 内容 | 例 |
|---|---|---|
| **Sectioning** | 独立したサブタスクを**並列実行** | 複数の guardrails を同時実行、複数の評価を同時実行 |
| **Voting** | 同じ処理を**異なるモデルやプロンプト**で実行 | 正しい結果を**投票**で決める |

### Prompt Chaining

> 参照ページ: p.232

```mermaid
flowchart LR
    I["Input"] --> L1["LLM 1"]
    L1 --> L2["LLM 2"]
    L2 --> G{"GATE"}
    G --> L3["LLM 3"]
    G --> F["FAIL"]
    style G fill:#FFC000,stroke:#b38600,color:#fff
    style F fill:#FF0000,stroke:#990000,color:#fff
```

- タスクが**既知の離散的なステップの順序**を持つときに使う
- 各 LLM は**前の LLM の出力**を処理する
- 「**gates**」を追加して、途中で軌道を保ったり**早期終了**したりできる
- 例
  - ドキュメントを書き、それを複数言語に翻訳する
  - アウトラインを書き、スライドを作る

### Evaluator - Optimizer

> 参照ページ: p.233

```mermaid
flowchart LR
    IN((" ")) --> G["Generator"]
    G --> E["Evaluator"]
    E -->|Feedback| G
    E --> OUT((" "))
```

- 1 つの LLM が応答を**生成**し、別の LLM がその応答を**評価**する
- 不十分なら**フィードバック**を返して再試行する
- 例
  - コードレビューを行い、その推奨事項を取り込む
  - 複数ラウンドが必要な複雑な検索

## エージェントの短期・長期メモリ（Short and Long-Term Agent Memory）

> 参照ページ: p.234

### メモリの追加

> 参照ページ: p.234

```mermaid
flowchart TB
    M["エージェントのメモリ"] --> ST["Short-term<br/>セッション内のチャット履歴"]
    M --> LT["Long-term<br/>抽出されたインサイト"]
    ST --> S1["ElastiCache"]
    ST --> S2["MemoryDB"]
    ST --> S3["DynamoDB"]
    LT --> L1["DynamoDB"]
    LT --> L4["SQLLite"]
    LT --> L5["RDS"]
    LT --> L6["Aurora"]
    LT --> L2["AgentCore Memory"]
    LT --> L3["Mem0<br/>（Strands が使用）"]
    class S1,S2,S3,L1,L5,L6 db
    class L2 ml
    classDef db fill:#C925D1,stroke:#7d1782,color:#fff
    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

#### 短期メモリ（Short-term）

- **セッション内のチャット履歴** / 直近のコンテキスト
- **会話**を可能にする
- セッション内の**イベント**
- インメモリでも、大規模な分散キャッシュでもよい
  - **ElastiCache**、**MemoryDB**、**DynamoDB** でも OK

#### 長期メモリ（Long-term）

- 「**抽出されたインサイト（extracted insights）**」を保存する
  - 過去セッションの**要約**
  - **好み（preferences）**：例）コーディングスタイルやお気に入りのツール
  - 過去に与えた**事実（facts）**
- 「**Memory Records**」：エージェントとのやり取りから得た**構造化情報**を保存
- 「**Strategies**」：user preferences、semantic facts、session summaries 用

#### 保存先

| 保存先 | 補足 |
|---|---|
| **DynamoDB、SQLLite、RDS、Aurora** など | 長期メモリの保存先 |
| **AgentCore Memory** | 後述 |
| **Mem0** | **Strands** が使用 |

- **Knowledge Bases** も長期メモリの一形態と捉えることができる
