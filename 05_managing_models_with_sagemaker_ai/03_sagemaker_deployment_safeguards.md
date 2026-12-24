# SageMaker のデプロイ安全策（SageMaker Deployment Safeguards）

> 参照ページ: p.314–316

## Deployment Guardrails と Shadow Tests

> 参照ページ: p.314

```mermaid
flowchart TB
    DG["Deployment Guardrails"] --> BG["Blue/Green Deployments<br/>（新しいモデルへのトラフィック移行を制御）"]
    DG --> R["Auto-rollbacks"]
    BG --> A["All at once"]
    BG --> C["Canary"]
    BG --> L["Linear"]
```

※ スライドの文章から作成した図（スライドに図はありません）

| 移行方式 | 内容 |
|---|---|
| **All at once** | すべてを移行してモニタリングし、**blue フリートを終了**する |
| **Canary** | **トラフィックのごく一部**だけを移行してモニタリングする |
| **Linear** | **等間隔のステップ**でトラフィックを移行する |

| 観点 | Deployment Guardrails | Shadow Tests |
|---|---|---|
| **目的** | **新しいモデルへのトラフィック移行**を制御する | **shadow variant** の性能を**本番（production）**と比較する |
| **対象** | **非同期（asynchronous）**または**リアルタイム推論**のエンドポイント | – |
| **Auto-rollbacks** | **自動ロールバック**の機能がある | – |
| **モニタリングと昇格（promote）** | – | **SageMaker コンソール**でモニタリングし、**いつ昇格させるか**を自分で判断する |

## SageMaker の各機能の組み合わせ（Putting them together）

> 参照ページ: p.315

![SageMaker の各機能の組み合わせ（スライド p.315）](images/03_p315_putting_them_together.png)

## SageMaker のその他の機能

> 参照ページ: p.316

| 機能 | ポイント |
|---|---|
| **SageMaker JumpStart** | - **model zoo** から**ワンクリック**でモデルとアルゴリズムを利用<br>- NLP、物体検出、画像分類などの **150 以上のオープンソースモデル** |
| **SageMaker Data Wrangler** | - **SageMaker Studio** 内でデータを**インポート / 変換 / 分析 / エクスポート** |
| **SageMaker Feature Store** | - Studio で特徴量（features）を**検索・発見・共有**<br>- **Online**（低レイテンシー）または **Offline**（トレーニングやバッチ推論向け）モード<br>- 特徴量は **Feature Groups** に整理される |
| **SageMaker Edge Manager** | - **エッジデバイス**向けのソフトウェアエージェント<br>- モデルは **SageMaker Neo** で最適化<br>- **モニタリング、ラベリング、再トレーニング**のためのデータを収集・サンプリング |
| **Asynchronous Inference endpoints** | - 非同期推論のエンドポイント |
