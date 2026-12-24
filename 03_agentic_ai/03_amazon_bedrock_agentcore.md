# Amazon Bedrock AgentCore

> 参照ページ: p.240–253

## Amazon Bedrock AgentCore 入門（Amazon AgentCore Introduction）

> 参照ページ: p.240–242

### Amazon Bedrock AgentCore とは

> 参照ページ: p.240

| 観点 | 内容 |
|---|---|
| **役割** | AI エージェントの**大規模なデプロイと運用** |
| **インフラ** | **サーバーレス（Serverless）**。Docker、ECR、ECS などに手を煩わせる必要がない |
| **対応フレームワーク** | **何でも動く**：OpenAI Agent SDK、LangGraph / LangChain、CrewAI、Google ADK など。**Bedrock Agents** にも AWS の **Strands** にも縛られない |
| **Strands の扱い** | 縛られないが、**Strands の方がサポートは手厚い** |
| **agentcore CLI** | エージェントを AWS へ簡単にデプロイできる |
| **ツールと機能（capabilities）** | エージェントに複数組み込める。コードを書かずに「**harness**」にまとめられる |
| **統合** | **Bedrock Knowledge Bases** |

### AgentCore の機能（Capabilities）

> 参照ページ: p.241

![AgentCore の機能構成：Agent と Agent Runtime の間に Identity / Tools / Memory / Gateways / Policies / Evaluations / Payments / Insights、全体の土台に Observability（スライド p.241）](images/03_p241_agentcore_capabilities.png)

### AgentCore Agent Runtime

> 参照ページ: p.242

```mermaid
flowchart TB
    A["エージェント"] -->|"Agentcore CLI<br/>（CodeBuild を使用）"| E["Amazon ECR"]
    D["独自の Docker コンテナ<br/>（必要なら）"] --> E
    E --> R["AgentCore Agent Runtime<br/>サーバーレスのエンドポイント（複数可）"]
    R --> C["Amazon CloudWatch<br/>GenAI Observability"]
    class E compute
    class R ml
    class C mgmt
    classDef compute fill:#ED7100,stroke:#9a4a00,color:#fff
    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
    classDef mgmt fill:#8C4FFF,stroke:#5a2fb3,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

| 観点 | 内容 |
|---|---|
| **デプロイ** | **ECR** にデプロイし、AgentCore の機能で強化する。**Agentcore CLI** がすべて管理してくれる |
| **Observability ダッシュボード** | 使用状況とパフォーマンスを追跡できる |

## AgentCore Memory とツール（AgentCore Memory and Tools）

> 参照ページ: p.243–244

### AgentCore Memory の追加

> 参照ページ: p.243

```mermaid
flowchart TB
    AM["AgentCore Memory"] --> ST["Short-term"]
    AM --> LT["Long-term"]
    ST --> SE["Session"]
    SE --> EV["Events"]
    LT --> MR["Memory Records"]
    MR --> SG["Strategies"]
    class AM ml
    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

| 観点 | Short-term | Long-term |
|---|---|---|
| **保存するもの** | セッション内のチャット履歴 / 直近のコンテキスト | 「**抽出されたインサイト**」：過去セッションの要約、好み（コーディングスタイルやお気に入りのツールなど）、過去に与えた事実 |
| **目的** | **会話**を可能にする | – |
| **API** | **Events** を含む **Session** オブジェクトが中心 | エージェントとのやり取りから得た構造化情報を保存する「**Memory Records**」 |
| **Memory Records の Strategies** | – | user preferences、semantic facts、session summaries 用 |

- これらはすべて**どこかに保存する必要がある**

| 保存先の選択肢 | 特徴 |
|---|---|
| **OpenAI Agents SDK** | **SQLLite** 実装を提供する |
| **AgentCore Memory** | より**スケール**し、**サーバーレス**なものが必要な場合 |

### AgentCore の組み込みツール

> 参照ページ: p.244

| ツール | 内容 |
|---|---|
| **Browser Tool** | ブラウザを制御して Web とやり取りできる |
| **Code Interpreter** | コードを実行できる（**隔離されたコンテナ**内）。**Python、JavaScript、TypeScript** |

## AgentCore：Bedrock Agents のインポート、Gateway、Identity

> 参照ページ: p.245–247

### Bedrock Agents のインポート

> 参照ページ: p.245

```mermaid
flowchart LR
    B["Bedrock Agents"] -->|"agentcore create --type import"| S["出力ディレクトリ<br/>Strands のコード<br/>（または LangChain / LangGraph）"]
    S --> T["他の AgentCore エージェントと<br/>同様にテスト・デプロイ"]
    class B ml
    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

| 観点 | 内容 |
|---|---|
| **Bedrock Agents の位置づけ** | **新規顧客向けには非推奨（deprecated）**。AWS は **AgentCore への移行**を推奨 |
| **インポート方法** | `agentcore create --type import` を実行するだけ。**agent-id**、**agent-alias-id**、**region** を指定する |
| **Bedrock 側の特徴** | 独自のエンドポイントの仕組みがある。エージェント構築はとても簡単 |

### AgentCore Gateway

> 参照ページ: p.246

![AgentCore Gateway の構成：Agent、Gateway endpoints、DB / Send message / Other services（スライド p.246）](images/03_p246_agentcore_gateway.png)

| 観点 | 内容 |
|---|---|
| **解決する課題** | **外部ツールを大規模に使う**こと |
| **役割** | **API、Lambda 関数、その他のサービスを MCP ツールに変換**する |
| **ターゲット** | **OpenAPI（REST）**、**Smithy** モデル（AWS 独自のもの）、**Lambda** |
| **アクセス方法** | エージェントは **Gateway endpoints** を通じてアクセスする |
| **セキュリティ** | **OAuth** のセキュリティ / 認証情報を管理する |
| **ツール選択** | **セマンティックなツール選択（Semantic tool selection）** |

### AgentCore Identity

> 参照ページ: p.247

| 観点 | 内容 |
|---|---|
| **対象** | **エージェント自身の identity**。先に扱った「ユーザー向けの OAuth identity やサービス接続」とは**別物** |
| **目的** | 外部ツールや AWS サービスへの**安全なアクセス** |
| **identity の管理** | すべてのエージェント identity の**中央リポジトリ**（**Cognito user pool** に似ている） |
| **認証情報** | **安全に保存** |
| **OAuth 2.0** | 対応。Google、GitHub、Slack、Salesforce、Atlassian を組み込みでサポート |

- 奥が深いが、すぐには必要ないことが多い（参照：https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/identity.html）

## AgentCore のポリシー（AgentCore Policies）

> 参照ページ: p.248–249

### Policy in AgentCore

> 参照ページ: p.248

![AI Agent → AgentCore Gateway（Policy Engine / Interception Point）→ Tools / APIs / MCP Servers（スライド p.248）](images/03_p248_policy_gateway_flow.png)

| 観点 | 内容 |
|---|---|
| **統合先** | **AgentCore Gateways** |
| **動作** | **ツール呼び出しをインターセプト**し、定義したポリシーに照らして評価する |
| **評価場所** | **エージェントのコードの外** |
| **定義方法** | **Cedar 言語**。**自然言語（NLP）**やフォームからも作成できる |
| **制御の粒度** | 非常に**きめ細かい**：誰が、どんな条件で、何をできるか |

```
permit (
  principal == Role::"refund-agent",
  action == Action::"process_refund",
  resource
) when { context.amount < 200 };
```

### Policy Enforcement

> 参照ページ: p.249

```mermaid
flowchart TB
    IR["Incoming Request"] --> FR{"Forbid Rule Matches?"}
    FR -->|Yes| D1["DENY"]
    FR -->|No| PR{"Permit Rule Matches?"}
    PR -->|Yes| AL["ALLOW"]
    PR -->|No| D2["DENY (Default)"]
```

| 原則 | 内容 |
|---|---|
| **デフォルトで拒否（Deny by default）** | 明示的に許可されない限り、すべてのアクションは拒否 |
| **コンテキストに基づく検証（Contextual validation）** | コンテキスト全体、**OAuth の sub-claims**、特定のツール引数を検証 |

| モード | 用途 |
|---|---|
| **Enforce mode** | アクションを**実際にブロック**する |
| **Log-only mode** | ポリシーを**テスト・検証**する |

## AgentCore の評価（AgentCore Evaluators）

> 参照ページ: p.250–253

### AgentCore Evaluations

> 参照ページ: p.250

| 観点 | 内容 |
|---|---|
| **評価すること** | タスクの実行、**エッジケース**の処理、**一貫性**の維持をどれだけうまくできるか |
| **統合先** | **Strands**、**LangGraph**、**OpenTelemetry**、**OpenInference** |
| **可視化** | **CloudWatch**：**AgentCore Observability Insights**、通常の CloudWatch アラート / アラーム |

| クロスリージョン推論（Cross-region inference） | 内容 |
|---|---|
| **リージョンの選択** | 処理に**最適なリージョンを自動選択** |
| **データの所在** | リクエスト元のリージョンに**常駐**する |
| **注意** | **暗号化**された状態で他リージョンに送信・処理されることがある |

### CloudWatch での可視化例

> 参照ページ: p.251

![AgentCore Evaluations の CloudWatch ダッシュボード例（スライド p.251）](images/03_p251_cloudwatch_visualization.png)

### 組み込み評価の一部（プロンプトテンプレート）

> 参照ページ: p.252

| 評価 | 観点 |
|---|---|
| **Correctness** | 事実として正しいか |
| **Helpfulness** | ユーザーの立場で役に立つか |
| **Conciseness** | 簡潔さ |
| **Instruction following** | 指示に従っているか |
| **Faithfulness** | 応答がコンテキスト / ソースに裏付けられているか |
| **Response relevance** | ユーザーのクエリとの関連性 |
| **Coherence** | 論理的な構成 |
| **Refusal** | はぐらかしていないか |
| **Goal success rate** | 目標の達成率 |
| **Tool selection and parameter accuracy** | ツール選択とパラメータの正確さ |
| **Harmfulness、Stereotyping** | 有害性、ステレオタイプ |

- 注意: 評価は指定した**フィルター**と**サンプリングレート**によって制限されることがある

### Custom Evaluators

> 参照ページ: p.253

![Create custom evaluator の画面（スライド p.253）](images/03_p253_custom_evaluator_console.png)

| 設定項目 | 内容 |
|---|---|
| **モデル** | **ジャッジとして使うモデル**を指定し、設定する |
| **プロンプト** | 評価を定義する。まずは組み込みのものから始めてもよい |
| **スケール（scales）** | 結果の範囲を**ラベル**にマッピング |
| **評価レベル** | **Session**、**trace**、**tool call** |
