# Managing Data for Generative AI：目次

> 出典：AWSCertifiedGenerativeAIDeveloper.pdf p.75–220

| # | ファイル | 対象ページ |
|---|---|---|
| 01 | [構造化データの扱い](01_dealing_with_structured_data.md) | p.76–81 |
| 02 | [Amazon Bedrock Data Automation](02_amazon_bedrock_data_automation.md) | p.82–91 |
| 03 | [SageMaker Data Wrangler](03_sagemaker_data_wrangler.md) | p.92–101 |
| 04 | [AWS Glue（AWS Glue・Glue Studio・Glue Data Quality）](04_aws_glue.md) | p.102–108 |
| 05 | [CloudWatch メトリクス](05_cloudwatch_metrics.md) | p.109–110 |
| 06 | [Amazon Transcribe](06_amazon_transcribe.md) | p.111–113 |
| 07 | [Amazon Comprehend（Comprehend・Lambda/Bedrock 連携・Comprehend Medical）](07_amazon_comprehend.md) | p.114–119 |
| 08 | [Amazon OpenSearch Service](08_amazon_opensearch_service.md) | p.120–144 |
| 09 | [Amazon S3 Vectors](09_amazon_s3_vectors.md) | p.145–150 |
| 10 | [Amazon RDS と Amazon Aurora](10_amazon_rds_and_aurora.md) | p.151–159 |
| 11 | [Amazon DynamoDB](11_amazon_dynamodb.md) | p.160–188 |
| 12 | [ベクトルストアを最新に保つ](12_keeping_your_vector_store_up_to_date.md) | p.189–191 |
| 13 | [Amazon Bedrock のリランカーモデル](13_re_ranker_modules_in_bedrock.md) | p.192 |
| 14 | [Amazon S3（ストレージクラス・ライフサイクル・レプリケーション・暗号化・アクセスログ・アクセスポイント）](14_amazon_s3.md) | p.193–220 |

## 統合した項目

- 04 は次の 3 項目を統合：AWS Glue / AWS Glue Studio / Glue Data Quality
- 07 は次の 3 項目を統合：Amazon Comprehend / Comprehend・Lambda・Bedrock の組み合わせ / Amazon Comprehend Medical
- 08 は次の 5 項目を統合：Amazon OpenSearch Service 入門 / OpenSearch のインデックス管理と安定性設計 / Amazon OpenSearch Service のパフォーマンス / Amazon OpenSearch Serverless / ベクトルストアとしての OpenSearch の利用とチューニング
  - このうち「Amazon OpenSearch Service 入門」は、元々 Intro to OpenSearch in GenAI / Introducing Amazon OpenSearch Service（part 1）/（part 2）の 3 項目を統合したもの
- 10 は次の 4 項目を統合：Amazon RDS / RDS と S3 ドキュメントリポジトリの併用 / Amazon Aurora / Amazon Aurora と pgvector 拡張
- 11 は DynamoDB 関連の次の 6 項目を統合：Amazon DynamoDB / Amazon DynamoDB - WCU & RCU / Amazon DynamoDB - Basic APIs / Amazon DynamoDB DAX / Amazon DynamoDB - TTL / DynamoDB and Generative AI
- 14 は次の 8 項目を統合：Amazon S3 ストレージクラス / Amazon S3 ライフサイクルルール / Amazon S3 レプリケーション / Amazon S3 レプリケーションの注意点 / S3 の暗号化 / S3 のデフォルト暗号化 / S3 アクセスログ / S3 アクセスポイント
- 09（Amazon S3 Vectors）はページが離れているため 14 に統合していない

## PDF に該当スライドが見つからなかった項目

| 項目 | 状況 |
|---|---|
| A note about S3 regional namespaces | p.75–220 に該当スライドなし（ファイル未作成） |
| About DSSE-KMS | PDF 全体に「DSSE」の記載なし（ファイル未作成） |

## 要確認箇所

| ファイル | ページ | 内容 |
|---|---|---|
| 08 | p.140 | 「Hierarchical Navigable Small World ()」の括弧内の略称がスライドで空欄 |
| 08 | p.141 | 「(, IVF)」で IVF 以外の手法名がスライドで欠落 |
| 08 | p.141 | FP16 の最後の項目が「What does」で途切れている |
| 10 | p.159 | 「Can do similarity search with IVF or」で文が途切れている |
| 12 | p.190 | データソースのうち SharePoint・Dropbox はラベルがなく、アイコンから判読 |
