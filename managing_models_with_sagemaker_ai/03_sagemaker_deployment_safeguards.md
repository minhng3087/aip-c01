# SageMaker のデプロイ安全策（SageMaker Deployment Safeguards）

> 参照ページ: p.314–316

## Deployment Guardrails と Shadow Tests

> 参照ページ: p.314

```mermaid
flowchart TB
    DG["Deployment Guardrails<br/>（Blue/Green Deployments）"] --> A["All at once"]
    DG --> C["Canary"]
    DG --> L["Linear"]
    DG --> R["Auto-rollbacks"]
```

※ スライドの文章から作成した図（スライドに図はありません）

- **Deployment Guardrails**
  - **非同期（asynchronous）**または**リアルタイム推論**のエンドポイントが対象
  - **新しいモデルへのトラフィック移行**を制御する
  - 「**Blue/Green Deployments**」

| 移行方式 | 内容 |
|---|---|
| **All at once** | すべてを移行してモニタリングし、**blue フリートを終了**する |
| **Canary** | **トラフィックの一部**だけを移行してモニタリングする |
| **Linear** | **等間隔のステップ**でトラフィックを移行する |

- **Auto-rollbacks**（自動ロールバック）
- **Shadow Tests**
  - **shadow variant** の性能を**本番（production）**と比較する
  - **SageMaker コンソール**でモニタリングし、**いつ昇格（promote）させるか**を自分で判断する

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
