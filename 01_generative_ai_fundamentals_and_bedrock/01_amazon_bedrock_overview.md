# Amazon Bedrock 概要（Amazon Bedrock Overview）

> 参照ページ: p.17–24

```mermaid
mindmap
  root((Amazon Bedrock))
    基盤モデル FM
      サードパーティ
      Amazon Titan / Nova
    API エンドポイント
      bedrock
      bedrock-runtime
      bedrock-agent
      bedrock-agent-runtime
    Converse API
    IAM 権限
    Model Access と料金
    Playground
```

※ スライドの文章から作成した図（スライドに図はありません）

## 基盤モデル（Foundation Models）

> 参照ページ: p.17

- **基盤モデル（Foundation Model, FM）**：巨大な事前学習済み **transformer** モデル
- 特定タスク向けに **fine-tuning** したり、新しいアプリケーションに適用したりして使う
- 代表例：

| モデル | 提供元 |
|---|---|
| GPT-n | OpenAI |
| Claude | Anthropic |
| DALL-E | OpenAI, Microsoft |
| LLaMa | Meta |
| DeepSeek | – |
| Nova | – |

## AWS で利用できる基盤モデル（Base Models）

> 参照ページ: p.18

| モデル | 提供元 | 主な用途 |
|---|---|---|
| Jurassic-2 | AI21labs | 多言語 LLM によるテキスト生成（スペイン語・フランス語・ドイツ語・ポルトガル語・イタリア語・オランダ語） |
| Claude | Anthropic | 会話用 LLM、質問応答、ワークフロー自動化 |
| Stable Diffusion | stability.ai | 画像・アート・ロゴ・デザイン生成 |
| Llama | Meta | LLM |
| **Amazon Titan** | Amazon | テキスト要約、テキスト生成、Q&A、**Embeddings**（パーソナライズ、検索） |
| Amazon Nova Pro | Amazon | LLM のモデル群（portfolio of models） |
| Amazon Nova Reels | Amazon | 動画 |

## Amazon Bedrock とは

> 参照ページ: p.19

- **生成 AI の基盤モデル（FM）を呼び出すための API**
  - チャット・テキスト・画像モデルを呼び出せる
  - 既製モデル、**自分で fine-tuning したモデル**、**自前のモデル**を利用可能
  - サードパーティモデルは、各社の料金体系で **AWS 経由で請求**される
  - **RAG（検索拡張生成, Retrieval-Augmented Generation）** をサポート
  - **LLM エージェント**をサポート
- **Serverless**
- **SageMaker Canvas** と統合可能

## Bedrock の API エンドポイント

> 参照ページ: p.20

```mermaid
flowchart LR
    subgraph M["管理系"]
        A["bedrock<br/>モデルの管理・デプロイ・学習"]
        C["bedrock-agent<br/>エージェント・Knowledge Bases の管理・デプロイ・学習"]
    end
    subgraph R["推論系"]
        B["bedrock-runtime<br/>モデルに対する推論"]
        D["bedrock-agent-runtime<br/>エージェント・Knowledge Bases に対する推論"]
    end
    B --> B1["Converse / ConverseStream<br/>InvokeModel / InvokeModelWithResponseStream"]
    D --> D1["InvokeAgent / Retrieve<br/>RetrieveAndGenerate"]
```

※ スライドの文章から作成した図（スライドに図はありません）

| エンドポイント | 役割 | 主な API |
|---|---|---|
| **bedrock** | モデルの管理・デプロイ・学習 | – |
| **bedrock-runtime** | モデルに対する推論（プロンプト実行、**embeddings 生成**） | **Converse**, **ConverseStream**, **InvokeModel**, **InvokeModelWithResponseStream** |
| **bedrock-agent** | LLM エージェントと **Knowledge Bases** の管理・デプロイ・学習 | – |
| **bedrock-agent-runtime** | エージェントと Knowledge Bases に対する推論 | **InvokeAgent**, **Retrieve**, **RetrieveAndGenerate** |

## Converse API の詳細

> 参照ページ: p.21

- **messages をサポートするモデル向けの統一 API（Unified API）**
- プロンプトは **messages** フィールドで指定（または **Prompt Management の ARN** を指定）
- **modelId** を指定する
- オプション：
  - モデル固有のフィールド
  - **Guardrails**
  - 設定（max tokens、temperature など）
  - **Prompt variables**
  - **Tools**（エージェント型 AI 用）
- リクエスト：`POST /model/modelId/converse`

| リクエストのフィールド（スライドより） | 内容 |
|---|---|
| `messages` | `role` と `content` を持つメッセージ |
| `system` | システムプロンプト |
| `inferenceConfig` | `maxTokens`, `stopSequences`, `temperature`, `topP` |
| `guardrailConfig` | `guardrailIdentifier`, `guardrailVersion`, `trace` |
| `promptVariables` | Prompt variables |
| `toolConfig` | `toolChoice`, `tools` |
| `outputConfig` | `textFormat`（`structure`, `type`） |
| `additionalModelRequestFields` / `additionalModelResponseFieldPaths` | モデル固有のフィールド |
| `performanceConfig` | `latency` |
| `serviceTier` | `type` |
| `requestMetadata` | リクエストのメタデータ |

## Bedrock の IAM 権限

> 参照ページ: p.22

- **IAM ユーザーで利用する（root ユーザーは不可）**
- ユーザーには Bedrock 関連の権限が必要：
  - **AmazonBedrockFullAccess**
  - **AmazonBedrockReadOnly**

## Amazon Bedrock：Model Access

> 参照ページ: p.23

- 特定モデルへの**アクセス申請は段階的に不要**になりつつある（Amazon が廃止を進めている）
- **料金は必ず確認**すること：aws.amazon.com/bedrock/pricing

## Playground

> 参照ページ: p.24

- Bedrock には **playground** 環境がある：
  - Chat
  - Text
  - Images
- 事前に Model Access が必要（おそらく既に持っている）
- **独自のカスタムモデルやインポートしたモデルの評価**にも便利
