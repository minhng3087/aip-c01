# Agentic AI：目次

> 出典：AWSCertifiedGenerativeAIDeveloper.pdf p.221–283

| # | ファイル | 対象ページ |
|---|---|---|
| 01 | [Bedrock の LLM エージェント（エージェント・マルチエージェント・メモリ）](01_llm_agents_in_bedrock.md) | p.222–234 |
| 02 | [エージェントフレームワーク（Strands Agents・Agent Squad）](02_strands_agents_and_agent_squad.md) | p.235–239 |
| 03 | [Amazon Bedrock AgentCore](03_amazon_bedrock_agentcore.md) | p.240–253 |
| 04 | [MCP と OpenAPI によるツール利用](04_mcp_and_openapi_tool_usage.md) | p.256–258 |
| 05 | [Humans in the Loop](05_humans_in_the_loop.md) | p.259 |
| 06 | [Amazon Q Apps](06_amazon_q_apps.md) | p.260–265 |
| 07 | [Amazon Quick](07_amazon_quick.md) | p.266–283 |

- 注意: 「Kiro: Agentic AI for Developers」はスライドに該当ページがないため収録していない
- 注意: p.254–255（Lab: Strands Agents, AgentCore, Agent Squad）は収録していない

## 統合した項目

- 01 は次の 3 項目を統合：LLM Agents in Bedrock / Multi-Agent Workflows / Short and Long-Term Agent Memory
- 02 は次の 2 項目を統合：Strands Agents / Agent Squad
- 03 は次の 5 項目を統合：Amazon AgentCore Introduction / AgentCore Memory and Tools / AgentCore：Bedrock Agents のインポート、Gateway、Identity / AgentCore Policies / AgentCore Evaluators
- 04 は次の 2 項目を統合：Model Context Protocol（MCP）/ OpenAPI and Tool Usage
- 07 は次の 6 項目を統合：Introducing Amazon Quick / Chat と Agents / Spaces・Knowledge・Index・Connectors / Quick Flows と Quick Automate / Research と Apps / セキュリティ・料金・制限

## 各ファイルの見出し

### 01. [Bedrock の LLM エージェント（エージェント・マルチエージェント・メモリ）](01_llm_agents_in_bedrock.md)

- Bedrock の LLM エージェント（LLM Agents in Bedrock）
  - LLM エージェントとは
  - より実践的な見方
  - エージェントはどうやって使うツールを判断するか
    - Action Groups（ツールの定義）
    - Knowledge Bases（Agentic RAG）
    - Code Interpreter
  - Bedrock Agents のデプロイ
  - 例：全部を組み合わせる
- マルチエージェントワークフロー（Multi-Agent Workflows）
  - マルチエージェントシステム：Manager（Orchestrator – Workers）
  - なぜ複数エージェント（augmented LLM）を使うのか
  - Routing
  - Parallelization
  - Prompt Chaining
  - Evaluator - Optimizer
- エージェントの短期・長期メモリ（Short and Long-Term Agent Memory）
  - メモリの追加
    - 短期メモリ（Short-term）
    - 長期メモリ（Long-term）
    - 保存先

### 02. [エージェントフレームワーク（Strands Agents・Agent Squad）](02_strands_agents_and_agent_squad.md)

- Strands Agents
  - Strands Agents とは
  - Strands の組み込みツール（一部）
  - Strands Agent Loop
  - Strands quickstart
- Agent Squad
  - AWS Agent Squad

### 03. [Amazon Bedrock AgentCore](03_amazon_bedrock_agentcore.md)

- Amazon Bedrock AgentCore 入門（Amazon AgentCore Introduction）
  - Amazon Bedrock AgentCore とは
  - AgentCore の機能（Capabilities）
  - AgentCore Agent Runtime
- AgentCore Memory とツール（AgentCore Memory and Tools）
  - AgentCore Memory の追加
  - AgentCore の組み込みツール
- AgentCore：Bedrock Agents のインポート、Gateway、Identity
  - Bedrock Agents のインポート
  - AgentCore Gateway
  - AgentCore Identity
- AgentCore のポリシー（AgentCore Policies）
  - Policy in AgentCore
  - Policy Enforcement
- AgentCore の評価（AgentCore Evaluators）
  - AgentCore Evaluations
  - CloudWatch での可視化例
  - 組み込み評価の一部（プロンプトテンプレート）
  - Custom Evaluators

### 04. [MCP と OpenAPI によるツール利用](04_mcp_and_openapi_tool_usage.md)

- Model Context Protocol（MCP）
  - MCP とは
  - 独自の MCP サーバーのデプロイ
- OpenAPI とツール利用（OpenAPI and Tool Usage）
  - OpenAPI と生成 AI

### 05. [Humans in the Loop](05_humans_in_the_loop.md)

- Humans in the Loop

### 06. [Amazon Q Apps](06_amazon_q_apps.md)

- Amazon Q Business
- Amazon Q Business の例
- Data Connectors と Plugins
- Amazon Q Business + IAM Identity Center
- Amazon Q Business：Admin Controls
- Amazon Q Apps（Q Business）

### 07. [Amazon Quick](07_amazon_quick.md)

- Amazon Quick の紹介（Introducing Amazon Quick）
  - Amazon Quick とは
  - Amazon Quick が解決する課題
  - AWS 上の ChatGPT、Claude、Gemini ではなく Quick を選ぶ理由
- Amazon Quick の仕組み：Chat と Agents
  - 構成要素（The Building Blocks）
  - Chat：メインのインターフェース
    - 回答のスコープ（Scope the answer）
    - 会話の中でできること（In the conversation）
  - Chat Agents
- Amazon Quick を自社データにグラウンディングする（Spaces、Knowledge、Index、Connectors）
  - Spaces：チームの共有コンテキスト
  - Knowledge と Quick Index
  - Connectors と Integrations
- Quick Flows と Quick Automate による業務の自動化
  - Quick Flows：定型タスクの自動化
  - Flow のステップタイプ（The Palette）
  - Quick Flows と Quick Automate の比較
- Amazon Quick で成果物を作る：Research と Apps
  - Research Mode
  - Apps in Quick：ノーコード Web アプリケーション
    - 得られるもの（What you get）
- Amazon Quick の運用：セキュリティ、料金、制限
  - セキュリティとガバナンス
  - 料金：4 つのプラン
  - 制限事項と注意点
