# エージェントフレームワーク（Strands Agents・Agent Squad）

> 参照ページ: p.235–239

## Strands Agents

> 参照ページ: p.235–238

### Strands Agents とは

> 参照ページ: p.235

| 観点 | 内容 |
|---|---|
| **種類** | エージェント用の **Python SDK** の 1 つ（OpenAI Agents SDK、CrewAI、LangGraph、Google ADK と同類） |
| **公開形態** | Amazon が**オープンソース**で公開 |
| **作れるもの** | **専門エージェント**、**マルチエージェントシステム**（複雑なタスク分解、協調的な問題解決） |
| **AWS との関係** | **統合が強い**（Bedrock models、Lambda、Step Functions など）。ただし **AWS に縛られず**、OpenAI などとも使える |
| **マルチモーダル** | テキスト、音声、画像、動画 |
| **プロトコル** | **MCP（Model Context Protocol）** 対応 |

### Strands の組み込みツール（一部）

> 参照ページ: p.236

| 組み込みツール | 内容 |
|---|---|
| AWS Services / **boto3** | AWS サービスの利用 |
| RAG and memory in **Bedrock Knowledge Bases** | RAG とメモリ |
| **Mem0** | エージェントメモリとパーソナライズ |
| Run Python code | Python コードの実行 |
| http | 外部の何でも呼び出す |
| Run shell commands | シェルコマンドの実行 |
| Manipulate files | ファイル操作 |
| Coordinate agent swarms | エージェント群（swarm）の協調 |
| Speak（**Amazon Polly**） | 音声で話す |

- 任意の Python コードから**独自のカスタムツール**も作れる

### Strands Agent Loop

> 参照ページ: p.237

```mermaid
flowchart LR
    I["Input, context"] --> TS
    subgraph LOOP[" "]
        TS["Tool selection"] --> TE["Tool execution"]
        TE --> RS["LLM / Reasoning"]
        RS --> TS
    end
    LOOP --> R["Response"]
```

### Strands quickstart

> 参照ページ: p.238

- **カスタムツール**と**組み込みツール**を組み合わせた例
- `@tool` デコレータで Python 関数をカスタムツールとして定義する
- `Agent(tools=[...])` で strands-tools の組み込みツール（calculator、current_time、python_repl）とカスタムツールを渡す

```python
from strands import Agent, tool
from strands_tools import calculator, current_time, python_repl

# Define a custom tool as a Python function using the @tool decorator
@tool
def letter_counter(word: str, letter: str) -> int:
    if not isinstance(word, str) or not isinstance(letter, str):
        return 0
    if len(letter) != 1:
        raise ValueError("The 'letter' parameter must be a single character")
    return word.lower().count(letter.lower())

# Create an agent with tools from the strands-tools example tools package
# as well as our custom letter_counter tool
agent = Agent(tools=[calculator, current_time, python_repl, letter_counter])

# Ask the agent a question that uses the available tools
message = """
I have 4 requests:
1. What is the time right now?
2. Calculate 3111696 / 74088
3. Tell me how many letter R's are in the word "strawberry"
4. Output a script that does what we just spoke about!
   Use your python tools to confirm that the script works before outputting it
"""
agent(message)
```

- 出典：https://strandsagents.com/0.1.x/documentation/docs/user-guide/quickstart/

## Agent Squad

> 参照ページ: p.239

### AWS Agent Squad

> 参照ページ: p.239

```mermaid
flowchart LR
    IN["User input"] --> C["Classifier"]
    subgraph AG["Agents"]
        A["Agent A"]
        B["Agent B"]
        CC["Agent C"]
        D["Agent D"]
    end
    AG -->|"Fetch the agents' characteristics"| C
    C --> SA["Select Agent"]
    SA <--> AG
    SA --> AP["Agent processing"]
    AP --> OUT["Response"]
    AP -->|"Save agent conversation"| CH["Conversation history"]
    CH -->|"Fetch all agents' conversation history"| C
    class IN,OUT io
    classDef io fill:#4a86c8,stroke:#1f4e79,color:#fff
```

- 出典：awslabs/agent-squad リポジトリ（https://github.com/awslabs/agent-squad）

| 観点 | 内容 |
|---|---|
| **種類** | **マルチエージェントワークフロー**用のもう 1 つの**オープンソース**フレームワーク |
| **意図分類（intent classification）** | インテリジェントに分類し、クエリを**適切なエージェントにルーティング**する |
| **対応言語** | **Python と TypeScript** |
| **コンテキスト** | エージェント間で**共有** |
| **構築済みの部品** | 多数の**エージェントと classifier** |
| **Bedrock Agents** | 統合できる |
| **Bedrock Flows** | 拡張できる（会話メモリ、オーケストレーション） |
| **Supervisor Agent** | 複数の専門エージェントを協調させる（Strands と同様） |

| フレームワーク | 主眼 |
|---|---|
| **Agent Squad** | **ルーティング（routing）** |
| **Strands** | **単一エージェントループ内のツール利用** |
