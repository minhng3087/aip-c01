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

| 観点 | 内容 |
|---|---|
| **仕組み** | LLM に**ツール（tools）を与える** |
| **ツールの選択** | どのツールを何の目的で使うかは **LLM の裁量** |
| **ツールの使い方** | 各ツールに紐づく**プロンプト**が LLM に指示する |

| エージェントが持つ 3 つの要素 | 実際の中身 |
|---|---|
| **メモリ（memory）** | チャット履歴と外部データストアにすぎない |
| **計画（planning module）** | 質問を「ツールで解けそうなサブ質問」に分解する方法を LLM に与えるガイダンス |
| **ツール（tools）** | リクエストに答える過程で使える機能 |

- 出典：Nvidia が説明する LLM エージェントの概念図（https://developer.nvidia.com/blog/introduction-to-llm-agents）

### より実践的な見方

> 参照ページ: p.223

```mermaid
flowchart LR
    U["User Request"] <--> AG
    subgraph AG["Agent"]
        L["LLM<br/>（スライドではイラスト）"]
        L <--> T1["ツール 1<br/>（スライドではイラスト）"]
        L <--> T2["ツール 2<br/>（スライドではイラスト）"]
        L <--> T3["ツール 3<br/>（スライドではイラスト）"]
    end
    T1 <--> W["The Outside World<br/>（または少なくとも、より大きな環境）"]
    T2 <--> W
    T3 <--> W
    class U io
    classDef io fill:#4a86c8,stroke:#1f4e79,color:#fff
```

| 要素 | 内容 |
|---|---|
| **Tools** | tools API に渡される**ただの関数**。Bedrock では **Lambda 関数**にできる |
| **プロンプト** | LLM にツールの使い方を指示する |
| **ツールのアクセス先** | 外部情報、retriever、他の Python モジュール、サービスなどに**アクセスすることがある** |

### エージェントはどうやって使うツールを判断するか

> 参照ページ: p.224

![Agent prompt → 問題の分解 → Action Group(s)（Lambda function(s)）/ Knowledge Base(s) → Augmented prompt（スライド p.224）](images/01_p224_agent_tools_flow.png)

- まず扱う**基盤モデル（FM）**を用意する

#### Action Groups（ツールの定義）

| 観点 | 内容 |
|---|---|
| **役割** | Bedrock で**ツールを定義**する |
| **いつ使うか** | **プロンプト**で FM に伝える。例：「Use this function to determine the current weather in a city」 |
| **パラメータの定義** | ツール（**Lambda 関数**）が受け取るパラメータの**定義が必須**：name、**description**、type、required（必須かどうか） |
| **パラメータの定義方法** | **OpenAI 形式のスキーマ**、または Bedrock UI の**表**で視覚的に |
| **description が重要な理由** | LLM がユーザープロンプトから必要な情報を抽出するのに使う |
| **情報が足りないとき** | FM が**ユーザーに聞き返す**ことも許可できる |

#### Knowledge Bases（Agentic RAG）

| 観点 | 内容 |
|---|---|
| **エージェントとの関連付け** | エージェントに **Knowledge Bases** を紐づけることもできる |
| **いつ使うか** | ここでもプロンプトで LLM に伝える。例：「Use this for answering questions about X」 |
| **agentic RAG** | **RAG はツールの 1 つにすぎない**という形 |

#### Code Interpreter

- オプションの「**Code Interpreter**」で、エージェントが**自分でコードを書いて**質問に答えたりチャートを作ったりできる

### Bedrock Agents のデプロイ

> 参照ページ: p.225

```mermaid
flowchart LR
    AG["エージェント"] -->|作成| AL["alias<br/>デプロイされたスナップショット"]
    AL -->|alias ID| APP["アプリケーション"]
    APP -->|InvokeAgent| EP["Agents for Amazon Bedrock<br/>Runtime Endpoint"]
    class EP ml
    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

| スループット | 内容 |
|---|---|
| **On-Demand throughput（ODT）** | アカウントレベルで設定された**クォータ**の範囲でエージェントを実行 |
| **Provisioned throughput（PT）** | エージェント用に、より高いレートとトークン数を**購入**できる |

- 注意: 「**Bedrock Agents Classic**」は **AgentCore** に置き換えられつつある（詳細は後述）

### 例：全部を組み合わせる

> 参照ページ: p.226

```mermaid
flowchart LR
    A["エージェント"] --- K["Knowledge Base<br/>講師の書籍"]
    A --- T["ツール（Action Group）<br/>天気を調べる"]
    A --- G["Guardrails"]
    class K,G ml
    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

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

| 観点 | 内容 |
|---|---|
| **Orchestrator** | タスクを分解し、**worker LLM** に委任する |
| **Synthesizer** | worker の結果を統合する |
| **各 LLM** | **それぞれ独自のツールとメモリ**を持てる |
| **単一エージェントとの違い** | ツールを与える点は似ているが、**多数のツールを同時に**使うことがある |
| **使う場面** | **複雑な意思決定**が必要なワークフロー |
| **使わない場面** | それ以外は**決定論的ワークフロー（deterministic workflows）**でシンプルに保つ |
| **例** | 大きなタスクのために複数ファイルをさまざまな方法で操作するコーディングエージェント、複数言語への同時翻訳を依頼された翻訳ツール |

### なぜ複数エージェント（augmented LLM）を使うのか

> 参照ページ: p.228

| 理由 | 内容 |
|---|---|
| **ツールが多すぎる（Too many tools）** | 1 つのエージェントが適切なツールの選択に苦労する場合、特定ツールを持つ**専門エージェント**を複数用意した方がうまくいくことがある |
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

| 観点 | 内容 |
|---|---|
| **動作** | 「**router**」LLM が、多数の専門エージェントの中から**1 つだけ**を選んで呼び出す |
| **使う場面** | **単一の分類（classification）**が必要な複雑タスク |
| **例** | タスクに必要なモデルの大きさ、受け付けたカスタマーサービス問い合わせの種類 |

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
| **Voting** | 同じ処理を**異なるモデルやプロンプト**で実行し、正しい結果を**投票**で決める | – |

### Prompt Chaining

> 参照ページ: p.232

```mermaid
flowchart TB
    I["Input"] --> L1["LLM 1"]
    L1 --> L2["LLM 2"]
    L2 --> G{"GATE"}
    G --> L3["LLM 3"]
    G --> F["FAIL"]
    style G fill:#FFC000,stroke:#b38600,color:#fff
    style F fill:#FF0000,stroke:#990000,color:#fff
```

| 観点 | 内容 |
|---|---|
| **使う場面** | タスクが**既知の離散的なステップの順序**を持つとき |
| **動作** | 各 LLM は**前の LLM の出力**を処理する |
| **gates** | 追加すると、途中で軌道を保ったり**早期終了**したりできる |
| **例** | ドキュメントを書き、それを複数言語に翻訳する / アウトラインを書き、スライドを作る |

### Evaluator - Optimizer

> 参照ページ: p.233

```mermaid
flowchart LR
    IN((" ")) --> G["Generator"]
    G --> E["Evaluator"]
    E -->|Feedback| G
    E --> OUT((" "))
```

| 観点 | 内容 |
|---|---|
| **動作** | 1 つの LLM が応答を**生成**し、別の LLM がその応答を**評価**する |
| **不十分なとき** | **フィードバック**を返して再試行する |
| **例** | コードレビューを行い、その推奨事項を取り込む / 複数ラウンドが必要な複雑な検索 |

## エージェントの短期・長期メモリ（Short and Long-Term Agent Memory）

> 参照ページ: p.234

### メモリの追加

> 参照ページ: p.234

```mermaid
flowchart TB
    M["エージェントのメモリ"] --> ST["Short-term<br/>セッション内のチャット履歴"]
    M --> LT["Long-term<br/>抽出されたインサイト"]
    ST --> S0["インメモリ"]
    ST --> S1["ElastiCache"]
    ST --> S2["MemoryDB"]
    ST --> S3["DynamoDB"]
    LT --> L1["DynamoDB"]
    LT --> L4["SQLLite"]
    LT --> L5["RDS"]
    LT --> L6["Aurora など"]
    M --> L2["保存先：AgentCore Memory"]
    M --> L3["保存先：Mem0<br/>（Strands が使用）"]
    class S1,S2,S3,L1,L5,L6 db
    class L2 ml
    classDef db fill:#C925D1,stroke:#7d1782,color:#fff
    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

#### 短期メモリ（Short-term）

| 観点 | 内容 |
|---|---|
| **保存するもの** | **セッション内のチャット履歴** / 直近のコンテキスト、セッション内の**イベント** |
| **目的** | **会話**を可能にする |
| **置き場所** | インメモリでも、大規模な分散キャッシュでもよい（**ElastiCache**、**MemoryDB**、**DynamoDB** でも OK） |

#### 長期メモリ（Long-term）

| 観点 | 内容 |
|---|---|
| **保存するもの** | 「**抽出されたインサイト（extracted insights）**」：過去セッションの**要約**、**好み（preferences）**（例：コーディングスタイルやお気に入りのツール）、過去に与えた**事実（facts）** |
| **Memory Records** | エージェントとのやり取りから得た**構造化情報**を保存。user preferences、semantic facts、session summaries 用の「**Strategies**」がある |

#### 保存先

- メモリはすべて**どこかに保存する必要がある**

| 保存先 | 補足 |
|---|---|
| **DynamoDB、SQLLite、RDS、Aurora** など | 長期メモリの保存先 |
| **AgentCore Memory** | 後述 |
| **Mem0** | **Strands** が使用 |
| **Knowledge Bases** | 長期メモリの一形態と捉えることができる |
