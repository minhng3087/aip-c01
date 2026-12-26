# AWS Step Functions

> 参照ページ: p.366–373

## AWS Step Functions の基本

> 参照ページ: p.366–369

### Step Functions とは

> 参照ページ: p.366

| 観点 | 内容 |
|---|---|
| **役割** | **ワークフローの設計**に使う |
| **可視化** | 簡単に可視化できる |
| **エラー処理** | 高度な**エラー処理とリトライ**の仕組みを**コードの外**に持つ |
| **監査** | ワークフローの**履歴**を監査できる |
| **待機** | 任意の時間だけ「**Wait**」できる |
| **最大実行時間** | State Machine の実行は**最大 1 年** |

### 例：機械学習モデルのトレーニング

> 参照ページ: p.367

![機械学習モデルをトレーニングする Step Functions の定義とワークフロー（スライド p.367）](images/04_p367_train_ml_model.png)

### 例：機械学習モデルのチューニング

> 参照ページ: p.368

![機械学習モデルをチューニングする Step Functions の定義とワークフロー（スライド p.368）](images/04_p368_tune_ml_model.png)

### 例：バッチジョブの管理

> 参照ページ: p.369

![バッチジョブを管理する Step Functions の定義とワークフロー（スライド p.369）](images/04_p369_manage_batch_job.png)

## Step Functions の状態（States）

> 参照ページ: p.370

- ワークフローを **state machine**、ワークフローの各ステップを **state** と呼ぶ

![Map state のイメージ（スライド p.370）](images/04_p370_map_state.png)

| state の種類 | 内容 |
|---|---|
| **Task** | Lambda、その他の AWS サービス、サードパーティ API を使って何らかの処理を行う |
| **Choice** | **Choice Rules**（比較など）で**条件分岐**を追加する |
| **Wait** | 指定した時間だけ state machine を遅らせる |
| **Parallel** | **別々の実行ブランチ**を追加する |
| **Map** | データセットの**各項目に対して**一連のステップを**並列に**実行する。**データエンジニアリングに最も関係が深い**。JSON、S3 オブジェクト、CSV ファイルに対応 |
| **Pass、Succeed、Fail** | – |

## Circuit Breaker パターンと AI 連携

> 参照ページ: p.371–373

### Circuit Breaker パターン

> 参照ページ: p.371

![Step Functions、Lambda、DynamoDB による Circuit Breaker（スライド p.371）](images/04_p371_circuit_breaker.png)

| 観点 | 内容 |
|---|---|
| **目的** | **タイムアウトや失敗が続いているサービスの呼び出しを防ぐ**パターン |
| **復旧の検知** | サービスが再び機能するようになったことを検知する |
| **実装** | **Step Functions、Lambda、DynamoDB** で実装できる |
| **AI ワークフローの保護** | モデルが停止しているときに**フォールバックモデル**へルーティングする。または**機能を縮小したモード（degraded service mode）**に入る |

### ReAct パターンと生成 AI

> 参照ページ: p.372

```mermaid
flowchart LR
    RT["Reasoning Traces"] --> FM["FM"]
    FM --> RT
    FM -->|"Actions"| ENV["Environment"]
    ENV -->|"Observations"| FM
```

| 用途 | 内容 |
|---|---|
| **ReAct パターン**（Reasoning and Acting） | Step Functions がステップを**構造化されたワークフロー**としてオーケストレーションする。**Chain of thought** の推論、**専門特化した FM への動的ルーティング** |
| **モデルのレビューと承認** | **レビュー・承認プロセス**をオーケストレーションする |

### データサイズの上限と Bedrock 統合

> 参照ページ: p.373

| 課題 | 対策 |
|---|---|
| ステップ間で受け渡すデータは **256KB が上限** | 問題になる場合は、データを **DynamoDB や S3** に退避することが考えられる |

| 観点 | 内容 |
|---|---|
| **Bedrock との統合** | **InvokeModel** と **CreateModelCustomizationJob** の両方をサポート |
| **FM 呼び出しの連鎖** | Step Functions で**複数の FM 呼び出しをつなげられる** |
| **Guardrails** | InvokeModel には**指定した guardrails も含められる**。guardrails も連鎖できる |
