# MLFlow による LLM の実験管理

> 参照ページ: p.390

## MLFlow

> 参照ページ: p.390

![MLFlow Tracking Server と SageMaker のアカウント構成（スライド p.390）](images/06_p390_mlflow_sagemaker.png)

| 観点 | 内容 |
|---|---|
| **種類** | ML / 生成 AI ワークフロー向けの**オープンソース**プラットフォーム |
| **機能** | **オブザーバビリティ、評価、トラッキング、トレーシング、AI gateway** |
| **モデル** | モデルの管理とデプロイ |

### Amazon SageMaker AI との統合

> 参照ページ: p.390

| 観点 | 内容 |
|---|---|
| **提供形態** | **マネージドサービス**として SageMaker AI に統合されている |
| **統合対象の工程** | モデルの開発、管理、デプロイ、トラッキング |
| **統合ポイント** | SageMaker Studio、**SageMaker Model Registry**、SageMaker AI Inference、IAM、CloudTrail、EventBridge |
