# SageMaker Model Monitor と Clarify

> 参照ページ: p.326–330

## SageMaker Model Monitor の概要

> 参照ページ: p.326

![SageMaker Studio の Model Monitor 画面（スライド p.326）](images/06_p326_model_monitor_studio.png)

- デプロイ済みモデルの**品質の逸脱**について**アラート**を受け取れる（**CloudWatch** 経由）
- **データドリフト（data drift）**を可視化する
  - 例：入力特徴量の**ドリフトや欠損**により、ローンモデルが人々により多くの与信を与えるようになる
- **異常値と外れ値**を検出する
- **新しい特徴量**を検出する
- **コード不要**

## Model Monitor と SageMaker Clarify の統合

> 参照ページ: p.327

![Model Monitor と Clarify の画面（スライド p.327）](images/06_p327_model_monitor_clarify.png)

- **SageMaker Clarify** と統合されている
  - **SageMaker Clarify** は**潜在的なバイアス**を検出する
  - 例：異なるグループ / 年齢 / 所得層の間の**不均衡**
  - **Model Monitor** と組み合わせると、バイアスをモニタリングし、新たな潜在的バイアスを **CloudWatch** 経由で通知できる
- **SageMaker Clarify** はモデルの**振る舞いの説明**にも役立つ
  - **どの特徴量が予測に最も寄与しているか**を理解できる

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

```mermaid
flowchart LR
    MS["Monitoring Schedule"] --> MJ["Monitoring jobs"]
    MJ --> CW["CloudWatch<br/>メトリクス"]
    CW --> AL["アラーム"]
    AL --> CA["是正措置<br/>（再トレーニング・データ監査）"]
    class CW mgmt
    classDef mgmt fill:#8C4FFF,stroke:#5a2fb3,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

- データは **S3** に保存され、保護される
- モニタリングジョブは **Monitoring Schedule** でスケジュールされる
- メトリクスは **CloudWatch** に送信される
  - **CloudWatch の通知**でアラームをトリガーできる
  - その後、**是正措置**をとる（モデルの再トレーニング、データの監査）
- **Tensorboard、QuickSight、Tableau** と統合できる
  - または **SageMaker Studio** 内で可視化するだけでもよい

## モニタリングの種類（Monitoring Types）

> 参照ページ: p.330

| 種類 | ポイント |
|---|---|
| **データ品質のドリフト（Drift in data quality）** | - 自分で作成した**ベースライン**との相対比較<br>- 「品質」とは特徴量の**統計的性質**のこと |
| **モデル品質のドリフト（Drift in model quality）** | - 精度など<br>- **モデル品質のベースライン**で同様に動作する<br>- **Ground Truth のラベル**と統合できる |
| **バイアスドリフト（Bias drift）** | |
| **特徴量の寄与度のドリフト（Feature attribution drift）** | - **NDCG（Normalized Discounted Cumulative Gain）スコア**に基づく<br>- **トレーニングデータとライブデータ**の特徴量ランキングを比較する |
