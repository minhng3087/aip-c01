# SageMaker Model Monitor と Clarify

> 参照ページ: p.326–330

## SageMaker Model Monitor の概要

> 参照ページ: p.326

![SageMaker Studio の Model Monitor 画面（スライド p.326）](images/06_p326_model_monitor_studio.png)

| 機能 | 内容 |
|---|---|
| **アラート** | デプロイ済みモデルの**品質の逸脱**について通知を受け取れる（**CloudWatch** 経由） |
| **データドリフト（data drift）の可視化** | 例：入力特徴量の**ドリフトや欠損**により、ローンモデルが人々により多くの与信を与えるようになる |
| **検出** | **異常値と外れ値**、**新しい特徴量** |
| **コード** | **不要** |

## Model Monitor と SageMaker Clarify の統合

> 参照ページ: p.327

![Model Monitor と Clarify の画面（スライド p.327）](images/06_p327_model_monitor_clarify.png)

| 観点 | 内容 |
|---|---|
| **SageMaker Clarify：バイアスの検出** | **潜在的なバイアス**、つまり異なるグループ / 年齢 / 所得層の間の**不均衡**を検出する |
| **SageMaker Clarify：振る舞いの説明** | モデルの振る舞いの説明にも役立つ。**どの特徴量が予測に最も寄与しているか**を理解できる |
| **Model Monitor との統合** | バイアスをモニタリングし、新たな潜在的バイアスについて **CloudWatch** 経由でアラートを受け取れる |

## Clarify の事前トレーニングバイアス指標（Pre-training Bias Metrics）

> 参照ページ: p.328

| 指標 | 内容 |
|---|---|
| **Class Imbalance（CI）** | ある facet（人口統計グループ）のトレーニング値が、他より**少ない** |
| **Difference in Proportions of Labels（DPL）** | facet 値の間での**ポジティブな結果の不均衡** |
| **Kullback-Leibler Divergence（KL）、Jensen-Shannon Divergence（JS）** | facet ごとの**結果の分布がどれだけ乖離**しているか |
| **Lp-norm（LP）** | facet ごとの結果の分布の **P-norm の差** |
| **Total Variation Distance（TVD）** | facet ごとの結果の分布の **L1-norm の差** |
| **Kolmogorov-Smirnov（KS）** | facet ごとの分布における結果の**最大の乖離** |
| **Conditional Demographic Disparity（CDD）** | facet 間の結果の格差（**全体**および**サブグループ別**） |

## Model Monitor の仕組み

> 参照ページ: p.329

![Model Monitor のメトリクスのグラフ（スライド p.329）](images/06_p329_model_monitor_chart.png)

```mermaid
flowchart TB
    MS["Monitoring Schedule"] --> MJ["Monitoring jobs"]
    MJ --> CW["CloudWatch<br/>メトリクス"]
    CW -->|"CloudWatch の通知"| AL["アラーム"]
    AL --> CA["是正措置<br/>（再トレーニング・データ監査）"]
    class CW mgmt
    classDef mgmt fill:#8C4FFF,stroke:#5a2fb3,color:#fff
```

※ スライドの文章から作成した図（この流れの図はスライドにありません）

| 観点 | 内容 |
|---|---|
| **データの保存** | **S3** に保存され、保護される |
| **ジョブのスケジュール** | **Monitoring Schedule** でスケジュールされる |
| **メトリクス** | **CloudWatch** に送信される。**CloudWatch の通知**でアラームをトリガーできる |
| **アラーム後の是正措置** | モデルの再トレーニング、データの監査 |
| **可視化** | **Tensorboard、QuickSight、Tableau** と統合できる。または **SageMaker Studio** 内で可視化するだけでもよい |

## モニタリングの種類（Monitoring Types）

> 参照ページ: p.330

| 種類 | ポイント |
|---|---|
| **データ品質のドリフト（Drift in data quality）** | - 自分で作成した**ベースライン**との相対比較<br>- 「品質」とは単に特徴量の**統計的性質**のこと |
| **モデル品質のドリフト（Drift in model quality）** | - 精度など<br>- **モデル品質のベースライン**で同様に動作する<br>- **Ground Truth のラベル**と統合できる |
| **バイアスドリフト（Bias drift）** | – |
| **特徴量の寄与度のドリフト（Feature attribution drift）** | - **NDCG（Normalized Discounted Cumulative Gain）スコア**に基づく<br>- **トレーニングデータとライブデータ**の特徴量ランキングを比較する |
