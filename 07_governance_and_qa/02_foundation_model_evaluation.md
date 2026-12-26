# 基盤モデルの評価（評価手法・ROUGE / BLEU / BERTscore・Bedrock Model Evaluations）

> 参照ページ: p.420–430

## 基盤モデルの評価手法

> 参照ページ: p.420–424

### 人間による評価（Human Evaluation）

> 参照ページ: p.421

- 生成 AI は**複雑で非決定的（non-deterministic）**なため、測定が難しい
- **人間は多くの場合、最良のフィードバック源**になる

| 評価の観点 | 内容 |
|---|---|
| **UX** | そのモデルを使ってどう感じるか |
| **文脈** | 文脈上の関連性 / 配慮（sensitivity） |
| **創造性と柔軟性** | 予想外の問題や複雑な問題への対応 |

### ベンチマークデータセットによる評価

> 参照ページ: p.422

![ベンチマークデータセットによる評価の流れ（スライド p.422）](images/02_p422_benchmark_evaluation.png)

| 観点 | 内容 |
|---|---|
| **データセット** | 一般に、**SME** が作成したサンプルの質問（プロンプト）と回答のセット |
| **テストの対象** | **特定のアプリケーション**の性能や、**特定の種類の問題**（推論能力など）の性能をテストすることがある |
| **使いどころ** | **人間のフィードバックを得る前の初期指標**として役立つことがある |
| **よくある用途** | FM の「**リーダーボード**」によく使われる |
| **限界** | テストデータと評価データの質に左右される。指標に**欠陥や不足がある**可能性もある |

| 測定できるもの | 確認すること |
|---|---|
| **Accuracy** | 生成結果が「理想」の結果にどれだけ近いか |
| **Speed / Efficiency** | どれだけ速く結果が生成されたか |
| **Scalability** | データ、ユーザー、プロンプトの長さ、コンテキストが増えても耐えられるか |
| **Context retrieval** | システムが外部データを取得する場合、そのデータにどれだけ関連性があるか |

### 別のモデルを「judge」として使う

> 参照ページ: p.423

![Judge model による評価の流れ（スライド p.423）](images/02_p423_judge_model.png)

- 「**信頼できる（trusted）**」モデルを使い、テストプロンプトに対するレスポンスを評価する
- 効率重視で設計された「**小さな**」言語モデルのテストには、より向いているかもしれない

| 前提 | 注意点 |
|---|---|
| 「信頼できる」モデルがあること | 自分のモデルと judge モデルが**同じ問題を一部共有**していると、問題になる可能性がある |

### ハイブリッドアプローチ

> 参照ページ: p.424

- **人間による評価**と**ベンチマークベースの評価**を比較すると、**両方の限界**を明らかにできる

## ROUGE・BLEU・BERTscore による LLM の評価

> 参照ページ: p.425–428

### ROUGE

> 参照ページ: p.425

- **テキスト要約**と**機械翻訳**のための指標のセット
- モデルの出力と、評価用の正解（ground truth）の出力の間で**重複する「単位」の数**を数える。単位は単語、n-gram、文の断片

| 指標 | 内容 |
|---|---|
| **ROUGE-N** | **n-gram の重複**（一度に比較する単語数）。**ROUGE-1**：unigram（1 単語）、**ROUGE-2**：bigram（2 単語） |
| **ROUGE-L** | 生成テキストと参照テキストの**最長共通部分列（longest common subsequence）**を使う。**一貫性と話の順序**の評価に優れる |

計算例：

| 項目 | 値 |
|---|---|
| **参照テキスト** | Certified AI Practitioner |
| **参照の unigram** | Certified、AI、Practitioner |
| **参照の bigram** | Certified AI、AI Practitioner |
| **モデルの出力** | Certified ML Practitioner |
| **ROUGE-1** | **2/3** |
| **ROUGE-2** | **0** |

### BLEU

> 参照ページ: p.426

| 観点 | 内容 |
|---|---|
| **用途** | **機械翻訳**。機械翻訳と**人間の翻訳**を比較する |
| **測定対象** | **n-gram の Precision**。参照訳に出現する単語 / フレーズがどれだけあるかを確認する |
| **単位** | **文レベル**で機能する |
| **Brevity penalty** | **短すぎる翻訳**にペナルティを与える |
| **限界** | **流暢さと文法**の評価には限定的にしか使えない |

| 観点 | BLEU | ROUGE |
|---|---|---|
| **測るもの** | **Precision** | **Recall** |
| **比較対象** | すべての結果 | 「関連する」結果だけ（ROUGE の場合は重複した結果） |

### BERTscore

> 参照ページ: p.427

![embeddings による単語の意味の近さ（スライド p.427）](images/02_p427_bertscore_embeddings.png)

| 観点 | 内容 |
|---|---|
| **embeddings** | LLM は、単語の意味をベクトルとして保存する「**embeddings**」を利用している（簡略化した説明） |
| **測定対象** | embedding ベクトルを使い、モデルの出力と理想の出力の**意味的類似度（semantic similarity）**を比較する |
| **BERT** | GPT より前に登場した言語モデル |
| **強み** | 生成内容の意味を実質的に変えない**同義語や言い換えの影響を受けにくい** |

### 評価戦略の選び方

> 参照ページ: p.428

```mermaid
flowchart TB
    Q1{"ラベル付きデータが<br/>存在するか"}
    Q1 -->|"Yes"| Q2{"離散的な結果・出力を返す<br/>ユースケースか"}
    Q1 -->|"No"| Q3{"テストプロセスを<br/>自動化すべきか"}
    Q2 -->|"Yes"| A["Accuracy Metrics"]
    Q2 -->|"No"| S["Similarity Metrics"]
    Q3 -->|"No"| H["Human in the Loop（HIL）"]
    Q3 -->|"Yes"| L["LLM"]
```

| 戦略 | 評価の精度 | 特徴 | 例・方法 |
|---|---|---|---|
| **Accuracy Metrics** | **高い** | ユースケースは多くない | 従来の ML 指標（precision など） |
| **Similarity Metrics** | **中程度** | **人間の評価が必要になる場合がある**が、ユースケースは多い | ROUGE、コサイン類似度 [0,1] など |
| **Human in the Loop（HIL）** | **高い** | **コストと時間がかかる** | 事前に定義した評価ルールに基づく人間の手動フィードバック（例：GroundTruth を使用） |
| **LLM** | **不明**（LLM に依存） | **自動化**されている | 「信頼できる」LLM に出力を渡し、スコアと説明で結果を評価するよう指示する |

## Amazon Bedrock Model Evaluations

> 参照ページ: p.429–430

### 自動評価と人間ベースの評価

> 参照ページ: p.429

![Amazon Bedrock の自動モデル評価で使える組み込みデータセット（スライド p.429）](images/02_p429_built_in_datasets.png)

| 種類 | 内容 |
|---|---|
| **Automatic model evaluations** | **組み込みのタスクタイプ、データセット、指標**が多数ある。タスク：テキスト生成、要約、Q&A、分類 |
| **Human-based** | 用意したプロンプトデータセットに対して、**人間が 2 つのモデルを比較**する。作業チームは **Cognito、SageMaker Ground Truth、Amazon Augmented AI** のいずれかで設定する |

### LLM as a judge と RAG 評価ジョブ

> 参照ページ: p.430

```mermaid
flowchart TB
    PD[("Prompt Dataset")] --> P["Prompts"]
    PD --> R["Reference Responses & Contexts"]
    P --> RAG["RAG System"]
    RAG --> C["Contexts, Responses"]
    P --> J["Evaluator「judge」Model"]
    C --> J
    M["Prompts defining<br/>evaluation metrics"] --> J
    R --> J
    J --> S["Scores"]
```

**LLM as a judge** は **evaluator model** と **generator model** を使う。プロンプトデータセットは利用者が用意し、多くの指標を利用できる。

| RAG 評価ジョブ | 測定対象 | 指標 |
|---|---|---|
| **Retrieve only** | RAG ソースからの**検索** | **Relevance**（関連性）と **Coverage**（網羅性） |
| **Retrieve and generate** | 検索に加えて**レスポンス**も測定 | Correctness、Completeness、Helpfulness、Logical coherence など |

| RAG 評価ジョブの設定 | 内容 |
|---|---|
| **プロンプトデータセット** | **S3** に **JSON line 形式**で用意する |
| **独自の指標** | **追加できる**（judge モデル用のプロンプトに基づく） |
