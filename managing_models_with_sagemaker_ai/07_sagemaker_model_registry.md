# SageMaker Model Registry

> 参照ページ: p.331–332

## Model Registry の機能

> 参照ページ: p.331

```mermaid
flowchart TB
    A["Create Model Group"] --> B["Create SageMaker Pipeline"]
    B --> C["Register model versions from each run in model group"]
    C --> D["Add model group to Model Registry Collections"]
```

- モデルを**カタログ化**し、**モデルのバージョンを管理**する
- モデルに**メタデータを関連付け**る
- モデルの**承認ステータス（approval status）**を管理する
- モデルを**本番環境にデプロイ**する
- **CI/CD** でデプロイを自動化する
- モデルを**共有**する
- SageMaker Model と統合する

## Model Registry によるモデルの承認・昇格ワークフローの例

> 参照ページ: p.332

![Model Registry による承認・昇格ワークフローの例（スライド p.332）](images/07_p332_model_registry_approval_workflow.png)

- 出典：https://aws.amazon.com/blogs/machine-learning/build-an-amazon-sagemaker-model-registry-approval-and-promotion-workflow-with-human-intervention/
