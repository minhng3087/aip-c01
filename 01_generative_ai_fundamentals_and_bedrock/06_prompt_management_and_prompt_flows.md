# Amazon Bedrock Prompt Management と Prompt Flows

> 参照ページ: p.58–61

## Amazon Bedrock Prompt Management

> 参照ページ: p.58

### Prompt Management の機能

> 参照ページ: p.58

```mermaid
flowchart TB
    A["Create Prompt"] --> B["Test Prompt"]
    B --> C["Use Prompt"]
```

※ スライドの図には矢印がないため、並び順から矢印を補った図

| 観点 | 内容 |
|---|---|
| **再利用** | **再利用可能なプロンプト**を保存できる。専門的なプロンプトを**アプリケーション間で共有**できる |
| **バージョン** | **バージョン管理**できる |
| **変数（variables）** | 値のプレースホルダーをプロンプトに含められる。**二重の波括弧** `{{ }}` で囲む |
| **変数の例** | `Make me a music playlist for {{genre}} music with {{number}} songs` |
| **変数の用途** | 構造化されたユーザー入力をアプリケーションに渡す用途に使える |
| **Prompt Variants** | 異なるモデルや推論設定などに使い分けられる |
| **Prompt Builder** | Bedrock コンソールのツール。プロンプトを試せる |
| **関連付け** | プロンプトに **Tools** と **Caching** を関連付けられる |
| **Flow での利用** | テスト後、デプロイしたプロンプトは **Flow** 内で利用できる |

## Bedrock Prompt Flows（Amazon Bedrock Flows）

> 参照ページ: p.59–61

### Amazon Bedrock Flows とは

> 参照ページ: p.59

| 観点 | 内容 |
|---|---|
| **名称** | 一部のドキュメントではまだ「**Prompt Flows**」と呼ばれているが、より大きな「**Flows**」機能に統合された |
| **役割** | **プロンプトとモデルを連結**（chaining）する仕組み（他の用途もある） |
| **構成** | **Nodes** と、それらの間の **Connections** |
| **Connections** | **条件付き**にできる |
| **作成方法** | **Flow Builder** で視覚的に作成できる。または **API 経由で JSON で定義**することも可能 |
| **Agentic AI との関係** | 「**Agentic AI**」に関わる内容だが、そこまで複雑である必要はない |

- シンプルな Knowledge Base Flow の例（出典：aws-samples repo）：

![シンプルな Knowledge Base Flow（スライド p.59）](images/06_p59_simple_kb_flow.png)

### Flows でプロンプトを使う

> 参照ページ: p.60

| 観点 | 内容 |
|---|---|
| **コンポーネント** | **保存済みのプロンプト**を Flow のコンポーネントとして使える |
| **連結** | **条件**を使ってプロンプトを連結し、より複雑な処理ができる |
| **前処理・後処理** | Flows は入力と出力に対して**前処理・後処理を強制**できる |

- 例（Prompt flow builder の画面：single-prompt）：

![Prompt flow builder: single-prompt（スライド p.60）](images/06_p60_single_prompt_flow.png)

| 画面の例 | 値 |
|---|---|
| **MakePlaylist のメッセージ** | `Make me a {{genre}} playlist consisting of the following number of songs: {{number}}.` |
| **テスト入力** | `{"genre": "pop", "number": 3}` |
| **出力** | ポップソング 3 曲のプレイリスト |

### もう少し複雑な Flow

> 参照ページ: p.61

![もう少し複雑な Flow（スライド p.61）](images/06_p61_complex_flow.png)

- 出典：aws-samples repo
- 入力をまずプロンプトで**分類**し、**Condition ノード**で分岐する：

| 分類結果 | 分岐先 |
|---|---|
| `"DOCUMENTATION"` | **Knowledge base** ノード |
| それ以外（すべての条件が false） | 別のプロンプト（Prompt_answer_professional） |
