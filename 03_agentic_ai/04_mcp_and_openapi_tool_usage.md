# MCP と OpenAPI によるツール利用

> 参照ページ: p.256–258

## Model Context Protocol（MCP）

> 参照ページ: p.256–257

### MCP とは

> 参照ページ: p.256

```mermaid
flowchart TB
    AI["AI Applications"] --> MCP["MCP"]
    MCP --> D["Data and file systems"]
    MCP --> DV["Dev tools"]
    MCP --> P["Productivity tools"]
    O["…"]
```

| 観点 | 内容 |
|---|---|
| **役割** | **エージェントとツールのやり取り**のための**標準化されたインターフェース**。「**AI アプリケーションの USB-C ポートのようなもの**」（Anthropic） |
| **データ層** | **JSON-RPC 2.0** |
| **トランスポート** | **stdio** または **HTTP streaming** |
| **利点** | **一貫したやり取りのパターン**で外部ツールにアクセスできる。アプリが LLM に**コンテキストを提供する方法を標準化**する |
| **サーバーが公開できるもの** | **tools**、**resources**、**prompts** |
| **呼び出し側** | ほぼすべてのエージェント SDK が外部 **MCP サーバー**を呼び出せる（**Strands** も含む） |
| **代表的なサーバー** | GitHub、Atlassian、PostgreSQL、Slack、Google Maps、Udemy など |

### 独自の MCP サーバーのデプロイ

> 参照ページ: p.257

![AWS 公式の MCP アーキテクチャガイダンス（スライド p.257）](images/04_p257_mcp_server_architecture.png)

- 上図は AWS 公式の MCP アーキテクチャガイダンス
  - 注意: 試験ガイドや SkillBuilder の説明とは異なる

| 用途 | 使うもの |
|---|---|
| **ステートレスで軽量**なアクセス | **AWS Lambda** |
| **複雑なツール** | **Amazon ECS**（または **Fargate**） |
| MCP エンドポイントの公開 | **API Gateway** でも可能 |
| MCP サーバーのデプロイ | **AgentCore** でも可能 |
| クライアント側 | **MCP クライアントライブラリ**。プロトコルの複雑さを抽象化してくれる（車輪の再発明をしない） |

## OpenAPI とツール利用（OpenAPI and Tool Usage）

> 参照ページ: p.258

### OpenAPI と生成 AI

> 参照ページ: p.258

```mermaid
flowchart LR
    OA["OpenAPI schema"] -->|アップロード| S3["Amazon S3"]
    OA -->|編集| CON["コンソール"]
    S3 --> AG["Bedrock action groups<br/>参照してツール利用をガイド"]
    CON --> AG
    class S3 storage
    class AG ml
    classDef storage fill:#3F8624,stroke:#2a5a18,color:#fff
    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

| 観点 | 内容 |
|---|---|
| **元の用途** | 元は **Swagger**：Web サービスのインターフェースを定義する仕様 |
| **生成 AI での用途** | **FM とツールの間のインターフェース**の定義。**信頼性の高いツール操作**に役立つ |
| **関数定義の標準化** | ツールごとに**入力パラメータ、期待される出力、エラー条件**を定義する |
| **Bedrock action groups** | OpenAPI スキーマを使える。**S3 にアップロード**するか、**コンソールで編集**する |

```yaml
openapi: 3.1.0
info:
  title: Calculator Tool
  version: 1.0.0
paths:
  /add:
    get:
      operationId: add
      summary: Add two numbers
      parameters:
        - name: a
          in: query
          required: true
          schema: { type: number }
        - name: b
          in: query
          required: true
          schema: { type: number }
      responses:
        "200":
          description: Sum
          content:
            application/json:
              schema:
                type: object
                properties:
                  result:
                    type: number
```
