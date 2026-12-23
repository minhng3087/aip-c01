# Amazon Bedrock AgentCore

> 参照ページ: p.240–253

## Amazon Bedrock AgentCore 入門（Amazon AgentCore Introduction）

> 参照ページ: p.240–242

### Amazon Bedrock AgentCore とは

> 参照ページ: p.240

- AI エージェントの**大規模なデプロイと運用**を担う
  - Docker、ECR、ECS などに手を煩わせる必要がない
  - **サーバーレス（Serverless）**
- **どのエージェントフレームワークでも動く**
  - **Bedrock Agents に縛られない**
  - AWS の **Strands** フレームワークにも縛られない
  - OpenAI Agent SDK、LangGraph / LangChain、CrewAI、Google ADK など何でも
  - ただし **Strands の方がサポートは手厚い**
- 「**agentcore CLI**」で、エージェントを AWS へ簡単にデプロイできる
- エージェントに組み込める**ツールや機能（capabilities）**を複数備える
  - これらはコードを書かずに「**harness**」にまとめられる
- **Bedrock Knowledge Bases** と統合できる

### AgentCore の機能（Capabilities）

> 参照ページ: p.241

![AgentCore の機能構成：Agent と Agent Runtime の間に Identity / Tools / Memory / Gateways / Policies / Evaluations / Payments / Insights、全体の土台に Observability（スライド p.241）](images/03_p241_agentcore_capabilities.png)

### AgentCore Agent Runtime

> 参照ページ: p.242

- **サーバーレスのエンドポイント**
- エージェントを **ECR** にデプロイし、AgentCore の機能で強化する
  - **Agentcore CLI** が **CodeBuild** を使ってすべて管理してくれる
  - 必要なら**独自の Docker コンテナ**をビルドしてもよい
- **複数のエンドポイント**を持てる
- **Observability ダッシュボード**で使用状況とパフォーマンスを追跡できる
  - **CloudWatch** の「**GenAI Observability**」機能を通じて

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
    LT --> SG["Strategies"]
    class AM ml
    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

| 種類 | 内容 | API |
|---|---|---|
| **Short-term** | セッション内のチャット履歴 / 直近のコンテキスト。**会話**を可能にする | **Events** を含む **Session** オブジェクトが中心 |
| **Long-term** | 「**抽出されたインサイト**」を保存：過去セッションの要約、好み（コーディングスタイルやお気に入りのツールなど）、過去に与えた事実 | エージェントとのやり取りから得た構造化情報を保存する「**Memory Records**」 |

- Long-term には user preferences、semantic facts、session summaries 用の「**Strategies**」がある
- これらはすべてどこかに保存する必要がある
  - **OpenAI Agents SDK** は **SQLLite** 実装を提供する
  - しかし、より**スケール**し、**サーバーレス**なものが必要かもしれない
  - そこで **AgentCore Memory** の出番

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

- Bedrock には独自のエンドポイントの仕組みがある
  - しかし **Bedrock Agents は新規顧客向けには非推奨（deprecated）**
  - AWS は **AgentCore への移行**を推奨
- Bedrock でのエージェント構築はとても簡単
- インポートは `agentcore create --type import` を実行するだけ
  - **agent-id**、**agent-alias-id**、**region** を指定
  - 出力ディレクトリに **Strands** のコード（または LangChain / LangGraph）が生成される
  - そこから他の AgentCore エージェントと同様にテスト・デプロイできる

### AgentCore Gateway

> 参照ページ: p.246

![AgentCore Gateway の構成：Agent、Gateway endpoints、DB / Send message / Other services（スライド p.246）](images/03_p246_agentcore_gateway.png)

- **外部ツールを大規模に使う**際の課題に対応する
- **API、Lambda 関数、その他のサービスを MCP ツールに変換**する
  - ターゲット：**OpenAPI（REST）**、**Smithy** モデル（AWS 独自のもの）、**Lambda**
- エージェントは **Gateway endpoints** を通じてそれらにアクセスする
  - **OAuth** のセキュリティ / 認証情報を管理する
- **セマンティックなツール選択（Semantic tool selection）**

### AgentCore Identity

> 参照ページ: p.247

- 注意: 先に扱った「ユーザー向けの OAuth identity やサービス接続」とは**別物**
- これは**エージェント自身の identity**の話
  - 外部ツールや AWS サービスへの**安全なアクセス**
- すべてのエージェント identity の**中央リポジトリ**
  - **Cognito user pool** に似ている
- **安全な認証情報の保存**
- **OAuth 2.0** 対応
  - Google、GitHub、Slack、Salesforce、Atlassian を組み込みでサポート
- 奥が深いが、すぐには必要ないことが多い
  - 参照：https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/identity.html

## AgentCore のポリシー（AgentCore Policies）

> 参照ページ: p.248–249

### Policy in AgentCore

> 参照ページ: p.248

- **AgentCore Gateways** と統合される
- **ツール呼び出しをインターセプト**し、定義したポリシーに照らして評価する
- **Cedar 言語**で定義する
  - **自然言語（NLP）**やフォームからポリシーを作成することもできる
- 非常に**きめ細かい制御**：誰が、どんな条件で、何をできるか
- **エージェントのコードの外**で評価される

```
permit (
  principal == Role::"refund-agent",
  action == Action::"process_refund",
  resource
) when { context.amount < 200 };
```

![AI Agent → AgentCore Gateway（Policy Engine / Interception Point）→ Tools / APIs / MCP Servers（スライド p.248）](images/03_p248_policy_gateway_flow.png)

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

- **デフォルトで拒否（Deny by default）**
  - 明示的に許可されない限り、すべてのアクションは拒否
- **コンテキストに基づく検証（Contextual validation）**
  - コンテキスト全体、**OAuth の sub-claims**、特定のツール引数を検証

| モード | 用途 |
|---|---|
| **Enforce mode** | アクションを**実際にブロック**する |
| **Log-only mode** | ポリシーを**テスト・検証**する |

## AgentCore の評価（AgentCore Evaluators）

> 参照ページ: p.250–253

### AgentCore Evaluations

> 参照ページ: p.250

- エージェントが次の点をどれだけうまくできるかを評価する
  - タスクの実行
  - **エッジケース**の処理
  - **一貫性**の維持
- 統合先：**Strands**、**LangGraph**、**OpenTelemetry**、**OpenInference**
- 結果を **CloudWatch** で可視化
  - **AgentCore Observability Insights**
  - 通常の CloudWatch アラート / アラーム
- **クロスリージョン推論（Cross-region inference）**
  - 処理に**最適なリージョンを自動選択**
  - データはリクエスト元のリージョンに**常駐**する
  - ただし、**暗号化**された状態で他リージョンに送信・処理されることがある

### CloudWatch での可視化例

> 参照ページ: p.251

![AgentCore Evaluations の CloudWatch ダッシュボード例（スライド p.251）](images/03_p251_cloudwatch_visualization.png)

### 組み込み評価（プロンプトテンプレート）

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

- **ジャッジとして使うモデル**を指定し、設定する
- **プロンプト**で定義する
  - まずは組み込みのものから始めてもよい
- **スケール（scales）**を定義する
  - 結果の範囲を**ラベル**にマッピング
- **評価レベル**を定義する
  - **Session**、**trace**、**tool call**
