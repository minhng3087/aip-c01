# AWS KMS（Key Management Service）

> 参照ページ: p.495–498

## AWS KMS とは

> 参照ページ: p.495

- AWS サービスで「**暗号化（encryption）**」と聞いたら、**KMS である可能性が最も高い**

| 観点 | 内容 |
|---|---|
| **キーの管理** | 暗号化キーを **AWS が管理**してくれる |
| **認可** | **IAM** と完全に統合されている |
| **アクセス制御** | データへのアクセスを簡単に制御できる |
| **監査** | KMS Key の使用状況を **CloudTrail** で監査できる |
| **他サービスとの統合** | **ほとんどの AWS サービス**とシームレスに統合（EBS、S3、RDS、SSM など） |

- 注意: **シークレットを平文で絶対に保存してはならない。特にコードには保存しない**
  - KMS Key による暗号化は **API 呼び出し**（SDK、CLI）でも利用できる
  - **暗号化したシークレット**なら、コード / 環境変数に保存できる

## KMS Keys の種類：対称と非対称（KMS Keys Types）

> 参照ページ: p.496

- **KMS Keys** は **KMS Customer Master Key** の新しい名称

| 観点 | **Symmetric（対称）** | **Asymmetric（非対称）** |
|---|---|---|
| **キー** | **AES-256** | **RSA と ECC のキーペア** |
| **構成** | **1 つの暗号化キー**で暗号化と復号の両方を行う | **Public Key（暗号化）と Private Key（復号）のペア** |
| **用途** | KMS と統合された **AWS サービス**は Symmetric CMKs を使う | **Encrypt/Decrypt**、または **Sign/Verify** の操作 |
| **キーへのアクセス** | 暗号化されていない KMS Key には**アクセスできない**（使うには **KMS API の呼び出しが必須**） | Public Key は**ダウンロードできる**が、暗号化されていない Private Key には**アクセスできない** |
| **ユースケース** | – | **KMS API を呼び出せないユーザー**が **AWS の外部**で暗号化する |

## KMS Keys の種類：所有・管理者と料金（Types of KMS Keys）

> 参照ページ: p.497

![DynamoDB の暗号化キー管理の設定画面（スライド p.497）](images/07_p497_encryption_key_management.png)

| 種類 | 料金 | 該当するもの / キー名 |
|---|---|---|
| **AWS Owned Keys** | **無料** | SSE-S3、SSE-SQS、SSE-DDB（デフォルトキー） |
| **AWS Managed Key** | **無料** | `aws/service-name`（例：`aws/rds`、`aws/ebs`） |
| **Customer managed keys**（KMS で作成） | **$1 / 月** | – |
| **Customer managed keys**（インポート） | **$1 / 月** | – |

- 上記に加えて、**KMS への API 呼び出し**にも料金がかかる（**$0.03 / 10,000 回**）

### キーの自動ローテーション（Automatic Key rotation）

> 参照ページ: p.497

| キー | ローテーション |
|---|---|
| **AWS-managed KMS Key** | **1 年ごとに自動** |
| **Customer-managed KMS Key** | （**有効化が必須**）**自動**と**オンデマンド** |
| **Imported KMS Key** | **alias を使った手動ローテーションのみ** |

## リージョン間のスナップショットのコピー（Copying Snapshots across regions）

> 参照ページ: p.498

![暗号化された EBS スナップショットのリージョン間コピー（スライド p.498）](images/07_p498_copy_snapshot_across_regions.png)
