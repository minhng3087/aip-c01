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

- **再利用可能なプロンプト**を保存できる
  - 専門的なプロンプトを**アプリケーション間で共有**できる
- **バージョン管理**できる
- プロンプトに **変数（variables）**（値のプレースホルダー）を含められる
  - **二重の波括弧** `{{ }}` で囲む
  - 例：`Make me a music playlist for {{genre}} music with {{number}} songs`
  - 構造化されたユーザー入力をアプリケーションに渡す用途に使える
- **Prompt Variants**：異なるモデルや推論設定などに使い分けられる
- Bedrock コンソールの **Prompt Builder** ツールで試せる
- プロンプトに **Tools** と **Caching** を関連付けられる
- テスト後、デプロイしたプロンプトは **Flow** 内で利用できる

## Bedrock Prompt Flows（Amazon Bedrock Flows）

> 参照ページ: p.59–61

### Amazon Bedrock Flows とは

> 参照ページ: p.59

- 一部のドキュメントではまだ「**Prompt Flows**」と呼ばれているが、より大きな「**Flows**」機能に統合された
- **プロンプトとモデルを連結**（chaining）する仕組み（他の用途もある）
- Flow は **Nodes** と、それらの間の **Connections** で構成される
- **Connections は条件付き**にできる
- **Flow Builder** で視覚的に作成できる
  - または **API 経由で JSON で定義**することも可能
- 「**Agentic AI**」に関わる内容だが、そこまで複雑である必要はない

- シンプルな Knowledge Base Flow の例（出典：aws-samples repo）：

![シンプルな Knowledge Base Flow（スライド p.59）](images/06_p59_simple_kb_flow.png)

### Flows でプロンプトを使う

> 参照ページ: p.60

- **保存済みのプロンプト**を Flow のコンポーネントとして使える
- **条件**を使ってプロンプトを連結し、より複雑な処理ができる
- Flows は入力と出力に対して**前処理・後処理を強制**できる
- 例（Prompt flow builder の画面：single-prompt）：

![Prompt flow builder: single-prompt（スライド p.60）](images/06_p60_single_prompt_flow.png)

- MakePlaylist のメッセージ：`Make me a {{genre}} playlist consisting of the following number of songs: {{number}}.`
- テスト入力 `{"genre": "pop", "number": 3}` → ポップソング 3 曲のプレイリストが出力される

### もう少し複雑な Flow

> 参照ページ: p.61

- 出典：aws-samples repo

![もう少し複雑な Flow（スライド p.61）](images/06_p61_complex_flow.png)

- 実線 = **データ接続**（出力ポート → 入力ポート）、紫の点線 = **条件付き接続**（Condition ノードの分岐先）

- 入力をまずプロンプトで**分類**し、**Condition ノード**で分岐する
  - 分類結果が `"DOCUMENTATION"` → **Knowledge base** ノードへ
  - それ以外 → 別のプロンプト（Prompt_answer_professional）へ
