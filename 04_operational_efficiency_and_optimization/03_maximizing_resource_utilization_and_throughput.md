# リソース使用率とスループットの最大化（Maximizing Resource Utilization and Throughput）

> 参照ページ: p.290–291

## バッチ処理・キャパシティ計画・Tensor parallelism

> 参照ページ: p.290

![AWS Service Quotas の Amazon Bedrock 画面（スライド p.290）](images/03_p290_service_quotas_bedrock.png)

| 項目 | ポイント |
|---|---|
| **バッチ処理戦略（Batching strategies）** | - ベクトルストア向けの**埋め込み（embeddings）をまとめて処理**する<br>- **Bedrock Batch Inference**：多数のプロンプトを **S3** にまとめて投入し、レスポンスも **S3** で受け取る |
| **Bedrock のキャパシティ計画（Capacity planning）** | - 目標とする **TPM（tokens per minute）**、**RPM（requests per minute）**から考える<br>- **AWS Service Quotas** に Bedrock 用のツールがある（上図）<br>- 必要なら**クォータ引き上げ**を申請するか、**Provisioned Throughput** を使う<br>- **AWS CloudFormation** テンプレートもキャパシティ計画に役立つ |
| **Tensor parallelism** | - LLM の**重みを複数 GPU にシャーディング**する<br>- コンテナあたりの**メモリ使用率**が向上する |

## Provisioned Throughput・使用率モニタリング・Auto-scaling

> 参照ページ: p.291

![Purchase Provisioned Throughput の設定画面（スライド p.291）](images/03_p291_purchase_provisioned_throughput.png)

| Provisioned Throughput の観点 | 内容 |
|---|---|
| **プロビジョニングの単位** | Bedrock では **Tokens** 単位、または **Model Units（MU）** 単位（MU はトークンスループットに対応） |
| **必須のケース** | **カスタマイズしたモデル**ではプロビジョニングが**必須** |
| **有用なケース** | **大量リクエストで安定した性能**が必要な場合 |
| **推論時の指定** | 特定のモデルに対してプロビジョニングし、推論時は **provisioned model ARN を modelID として指定**する必要がある |

| 項目 | ポイント |
|---|---|
| **使用率モニタリング（Utilization monitoring）** | **CloudWatch** のダッシュボードが便利 / **AWS Cost Explorer** でモデルのコストを**業務機能ごとに配分**する |
| **Auto-scaling** | **サーバーレス**のソリューション：Lambda、Bedrock、OpenSearch serverless、AgentCore など |
