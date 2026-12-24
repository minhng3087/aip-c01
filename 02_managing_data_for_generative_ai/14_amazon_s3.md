# Amazon S3（ストレージクラス・ライフサイクル・レプリケーション・暗号化・アクセスログ・アクセスポイント）

> 参照ページ: p.193–220

## Amazon S3 ストレージクラス（Amazon S3 - Storage Classes）

> 参照ページ: p.193–200

### S3 ストレージクラス一覧

> 参照ページ: p.193

```mermaid
flowchart LR
    R["S3 ストレージクラス"] --> A["Amazon S3 Standard - General Purpose"]
    R --> B["Amazon S3 Standard-Infrequent Access - IA"]
    R --> C["Amazon S3 One Zone-Infrequent Access"]
    R --> D["Amazon S3 Glacier Instant Retrieval"]
    R --> E["Amazon S3 Glacier Flexible Retrieval"]
    R --> F["Amazon S3 Glacier Deep Archive"]
    R --> G["Amazon S3 Intelligent Tiering"]

    classDef storage fill:#3F8624,stroke:#2a5a18,color:#fff
    class A,B,C,D,E,F,G storage
```

※ スライドの文章から作成した図（スライドに図はありません）

- クラス間の移動は**手動**、または **S3 Lifecycle configurations** で行える

### 耐久性と可用性（Durability and Availability）

> 参照ページ: p.194

| 項目 | 内容 |
|---|---|
| **耐久性（Durability）** | 複数 AZ にまたがり**99.999999999%（イレブンナイン、11 9's）** |
| 耐久性の目安 | 10,000,000 オブジェクトを保存すると、平均して **10,000 年に 1 回** 1 オブジェクトを失う程度 |
| 耐久性のクラス差 | **全ストレージクラスで同じ** |
| **可用性（Availability）** | サービスがどれだけすぐに利用可能かの指標。**ストレージクラスによって異なる** |
| 可用性の例 | S3 Standard は **99.99%** = 年間 **53 分**利用できない |

### S3 Standard - General Purpose

> 参照ページ: p.195

| 観点 | 内容 |
|---|---|
| **可用性** | **99.99%** |
| **対象データ** | **頻繁にアクセスされるデータ** |
| **性能** | **低レイテンシ・高スループット** |
| **耐障害性** | **2 つの施設の同時障害**に耐える |
| **ユースケース** | ビッグデータ分析、モバイル・ゲームアプリ、コンテンツ配信など |

### 低頻度アクセス（Infrequent Access）クラス

> 参照ページ: p.196

- **アクセス頻度は低いが、必要なときは高速にアクセスしたい**データ向け
- **S3 Standard より低コスト**

| 項目 | S3 Standard-IA | S3 One Zone-IA |
|---|---|---|
| 可用性 | **99.9%** | **99.5%** |
| 耐久性 | – | **単一 AZ 内**で高耐久（99.999999999%）。**AZ が破壊されるとデータは失われる** |
| ユースケース | **災害復旧（Disaster Recovery）**、バックアップ | オンプレミスデータの**セカンダリバックアップ**、または**再作成可能なデータ**の保存 |

### Amazon S3 Glacier ストレージクラス

> 参照ページ: p.197

- **アーカイブ／バックアップ**向けの低コストなオブジェクトストレージ
- 料金：**ストレージ料金 + オブジェクト取り出し（retrieval）料金**

| クラス | 向いている用途 | 取り出し | 最低保存期間 |
|---|---|---|---|
| **Glacier Instant Retrieval** | **四半期に 1 回**アクセスするデータに最適 | **ミリ秒** | **90 日** |
| **Glacier Flexible Retrieval**（旧 Amazon S3 Glacier） | – | Expedited（1〜5 分）<br/>Standard（3〜5 時間）<br/>Bulk（5〜12 時間）– 無料 | **90 日** |
| **Glacier Deep Archive** | **長期保存** | Standard（12 時間）<br/>Bulk（48 時間） | **180 日** |

### S3 Intelligent-Tiering

> 参照ページ: p.198

- 少額の**月額モニタリング・自動階層化料金**がかかる
- 利用状況に応じて、オブジェクトを**アクセス階層間で自動的に移動**する
- S3 Intelligent-Tiering には**取り出し料金がない**

| 階層 | 種別 | 条件 |
|---|---|---|
| Frequent Access tier | 自動 | デフォルトの階層 |
| Infrequent Access tier | 自動 | **30 日間**アクセスされていないオブジェクト |
| Archive Instant Access tier | 自動 | **90 日間**アクセスされていないオブジェクト |
| Archive Access tier | 任意（optional） | **90 日〜700 日以上**で設定可能 |
| Deep Archive Access tier | 任意（optional） | **180 日〜700 日以上**で設定可能 |

### S3 ストレージクラスの比較

> 参照ページ: p.199

| 項目 | Standard | Intelligent-Tiering | Standard-IA | One Zone-IA | Glacier Instant Retrieval | Glacier Flexible Retrieval | Glacier Deep Archive |
|---|---|---|---|---|---|---|---|
| Durability | 99.999999999% == (11 9's) | 同左 | 同左 | 同左 | 同左 | 同左 | 同左 |
| Availability | 99.99% | 99.9% | 99.9% | 99.5% | 99.9% | 99.99% | 99.99% |
| Availability SLA | 99.9% | 99% | 99% | 99% | 99% | 99.9% | 99.9% |
| Availability Zones | >= 3 | >= 3 | >= 3 | 1 | >= 3 | >= 3 | >= 3 |
| Min. Storage Duration Charge | None | None | 30 Days | 30 Days | 90 Days | 90 Days | 180 Days |
| Min. Billable Object Size | None | None | 128 KB | 128 KB | 128 KB | 40 KB | 40 KB |
| Retrieval Fee | None | None | Per GB retrieved | Per GB retrieved | Per GB retrieved | Per GB retrieved | Per GB retrieved |

- 出典（スライド記載）：https://aws.amazon.com/s3/storage-classes/

### 料金比較（例：us-east-1）

> 参照ページ: p.200

| 項目 | Standard | Intelligent-Tiering | Standard-IA | One Zone-IA | Glacier Instant Retrieval | Glacier Flexible Retrieval | Glacier Deep Archive |
|---|---|---|---|---|---|---|---|
| Storage Cost（per GB per month） | $0.023 | $0.0025 - $0.023 | $0.0125 | $0.01 | $0.004 | $0.0036 | $0.00099 |
| Retrieval Cost（per 1000 request） | GET: $0.0004<br/>POST: $0.005 | GET: $0.0004<br/>POST: $0.005 | GET: $0.001<br/>POST: $0.01 | GET: $0.001<br/>POST: $0.01 | GET: $0.01<br/>POST: $0.02 | GET: $0.0004<br/>POST: $0.03<br/>Expedited: $10<br/>Standard: $0.05<br/>Bulk: free | GET: $0.0004<br/>POST: $0.05<br/>Standard: $0.10<br/>Bulk: $0.025 |
| Retrieval Time | Instantaneous | Instantaneous | Instantaneous | Instantaneous | Instantaneous | Expedited (1 – 5 mins)<br/>Standard (3 – 5 hours)<br/>Bulk (5 – 12 hours) | Standard (12 hours)<br/>Bulk (48 hours) |
| Monitoring Cost（per 1000 objects） | – | $0.0025 | – | – | – | – | – |

- 出典（スライド記載）：https://aws.amazon.com/s3/pricing/
- 注意: p.199 の Durability 行と p.200 の Retrieval Time「Instantaneous」は、スライドでは複数列にまたがる 1 セル（本表では各列に展開）

## Amazon S3 ライフサイクルルール（Amazon S3 - Lifecycle Rules）

> 参照ページ: p.201–205

### ストレージクラス間の移動

> 参照ページ: p.201

![ストレージクラス間の移行方向（スライド p.201）](images/14_p201_storage_class_transitions.png)

| 対象オブジェクト | 移行（transition）先 |
|---|---|
| **低頻度アクセス** | **Standard IA** |
| 高速アクセスが不要な**アーカイブ用** | **Glacier** または **Glacier Deep Archive** |

- オブジェクトの移動は **Lifecycle Rules** で自動化できる

### ライフサイクルルール

> 参照ページ: p.202

| アクション | 内容 | 例・用途 |
|---|---|---|
| **Transition Actions** | オブジェクトを別のストレージクラスへ移行するよう設定 | 作成 60 日後に Standard IA へ移動<br/>6 か月後にアーカイブのため Glacier へ移動 |
| **Expiration actions** | 一定期間後にオブジェクトを**期限切れ（削除）**にするよう設定 | アクセスログファイルを 365 日後に削除するよう設定できる<br/>古いバージョンのファイルの削除に使える（**バージョニング有効時**）<br/>**未完了の Multi-Part アップロード**の削除に使える |

| ルールの対象指定 | 例 |
|---|---|
| 特定の**プレフィックス** | `s3://mybucket/mp3/*` |
| 特定の**オブジェクトタグ** | `Department: Finance` |

### シナリオ 1：サムネイル画像

> 参照ページ: p.203

- 問題：EC2 上のアプリが、Amazon S3 にプロフィール写真がアップロードされた後にサムネイルを作成する。どう設計するか？

```mermaid
flowchart LR
    A["元画像<br/>Standard"] -->|"60 日後に transition"| B["Glacier"]
    C["サムネイル<br/>One-Zone IA"] -->|"60 日後に expire"| D["削除"]
```

※ スライドの文章から作成した図（スライドに図はありません）

| 対象 | 要件 | 解答：ストレージクラス | 解答：ライフサイクル設定 |
|---|---|---|---|
| **元画像** | 60 日間は**即時取り出し**でき、その後はユーザーが**最大 6 時間**待てる | **Standard** | 60 日後に **Glacier** へ移行 |
| **サムネイル** | **簡単に再作成でき**、保持は **60 日**だけでよい | **One-Zone IA** | 60 日後に**期限切れ（削除）** |

### シナリオ 2：削除オブジェクトの復元

> 参照ページ: p.204

| 期間 | 社内ルール（要件） |
|---|---|
| **30 日間** | 削除した S3 オブジェクトを**即時に復元**できる必要がある（ただし、発生はまれな可能性がある） |
| その後 **365 日まで** | 削除オブジェクトを **48 時間以内**に復元できる必要がある |

```mermaid
flowchart TB
    V["S3 Versioning 有効化<br/>削除は delete marker で隠れるだけ"] --> N["noncurrent versions"]
    N -->|"移行"| IA["Standard IA"]
    IA -->|"その後移行"| GDA["Glacier Deep Archive"]
```

※ スライドの文章から作成した図（スライドに図はありません）

| 解答の手順 | 内容 |
|---|---|
| 1. **S3 Versioning を有効化** | オブジェクトのバージョンを持たせる。「削除されたオブジェクト」は実際には **delete marker** で隠されているだけなので**復元できる** |
| 2. **Standard IA** へ移行 | 対象はオブジェクトの **noncurrent versions** |
| 3. その後 **Glacier Deep Archive** へ移行 | 対象は **noncurrent versions** |

### Amazon S3 Analytics – Storage Class Analysis

> 参照ページ: p.205

![S3 Analytics – Storage Class Analysis：S3 Bucket → S3 Analytics → .csv レポート（スライド p.205）](images/14_p205_s3_analytics.png)

| 観点 | 内容 |
|---|---|
| **役割** | オブジェクトを**適切なストレージクラスへ移行するタイミング**の判断を助ける |
| **推奨の対象** | **Standard** と **Standard IA**。**One-Zone IA や Glacier には対応しない** |
| **レポートの更新** | **毎日** |
| **分析結果が見え始めるまで** | **24〜48 時間** |
| **活用** | **Lifecycle Rules を作成（または改善）する最初の一歩**として有効 |

## Amazon S3 レプリケーション（Amazon S3 - Replication）

> 参照ページ: p.206

### レプリケーション（CRR と SRR）

> 参照ページ: p.206

![S3 レプリケーション：eu-west-1 の S3 Bucket から us-east-2 の S3 Bucket へ非同期レプリケーション（スライド p.206）](images/14_p206_s3_replication.png)

| 種類 | ユースケース |
|---|---|
| **Cross-Region Replication（CRR）** | コンプライアンス、より低レイテンシのアクセス、アカウント間のレプリケーション |
| **Same-Region Replication（SRR）** | ログ集約、本番アカウントとテストアカウント間のライブレプリケーション |

| 観点 | 内容 |
|---|---|
| **Versioning** | 送信元・送信先の**両バケットで有効化が必須** |
| **IAM 権限** | S3 に**適切な権限の付与が必須** |
| **バケットのアカウント** | **別の AWS アカウント**にあってもよい |
| **コピー方式** | **非同期（asynchronous）** |

## Amazon S3 レプリケーションの注意点（Amazon S3 - Replication - Notes）

> 参照ページ: p.207

### レプリケーションの注意点

> 参照ページ: p.207

#### 既存オブジェクトの扱い

> 参照ページ: p.207

| 対象 | レプリケートされるか |
|---|---|
| レプリケーション有効化後の**新しいオブジェクト** | される（**新しいオブジェクトのみ**） |
| **既存オブジェクト**、**レプリケーションに失敗したオブジェクト** | 任意で **S3 Batch Replication** を使えばレプリケートできる |

#### DELETE 操作

> 参照ページ: p.207

| 対象 | レプリケートされるか |
|---|---|
| **delete marker** | 送信元から送信先へ**レプリケート可能**（任意設定） |
| **バージョン ID 指定の削除** | **レプリケートされない**（悪意ある削除を防ぐため） |

#### レプリケーションの「連鎖（chaining）」はない

> 参照ページ: p.207

```mermaid
flowchart LR
    B1["bucket 1"] -->|"replication"| B2["bucket 2"]
    B2 -->|"replication"| B3["bucket 3"]
    B1 --x|"bucket 1 で作成したオブジェクトは<br/>bucket 3 にレプリケートされない"| B3

    classDef storage fill:#3F8624,stroke:#2a5a18,color:#fff
    class B1,B2,B3 storage
```

※ スライドの文章から作成した図（スライドに図はありません）

- bucket 1 → bucket 2 → bucket 3 とレプリケーションを設定しても、**bucket 1 で作成されたオブジェクトは bucket 3 にはレプリケートされない**

## S3 の暗号化（S3 Encryption）

> 参照ページ: p.208–215

### オブジェクト暗号化の 4 つの方法

> 参照ページ: p.208

```mermaid
flowchart TB
    E["S3 オブジェクト暗号化"] --> SSE["Server-Side Encryption - SSE"]
    E --> CSE["Client-Side Encryption"]
    SSE --> S3["SSE-S3<br/>デフォルトで有効"]
    SSE --> KMS["SSE-KMS"]
    SSE --> C["SSE-C"]
```

※ スライドの文章から作成した図（スライドに図はありません）

| 方法 | 内容 |
|---|---|
| **SSE-S3**（Server-Side Encryption with Amazon S3-Managed Keys） | **デフォルトで有効**。AWS が扱い・管理・所有する鍵で暗号化 |
| **SSE-KMS**（Server-Side Encryption with KMS Keys stored in AWS KMS） | **AWS KMS** で暗号化キーを管理 |
| **SSE-C**（Server-Side Encryption with Customer-Provided Keys） | **自分で暗号化キーを管理**したい場合 |
| **Client-Side Encryption** | クライアント側で暗号化 |

- S3 バケットのオブジェクトは、4 つの方法の**いずれか 1 つ**で暗号化できる
- 試験では、**どの方式がどの状況向けかを理解すること**が重要

### SSE-S3

> 参照ページ: p.209

![SSE-S3：User が HTTP(S) + Header でアップロードし、Amazon S3 内で S3 Owned Key により暗号化（スライド p.209）](images/14_p209_sse_s3.png)

| 観点 | 内容 |
|---|---|
| **鍵** | **AWS が扱い・管理・所有する鍵** |
| **暗号化の場所** | **サーバー側** |
| **暗号化方式** | **AES-256** |
| **必須のヘッダー** | **`"x-amz-server-side-encryption": "AES256"`** |
| **デフォルト** | **新しいバケット・新しいオブジェクトではデフォルトで有効** |

### SSE-KMS

> 参照ページ: p.210

![SSE-KMS：User が HTTP(S) + Header でアップロードし、Amazon S3 内で AWS KMS の KMS Key により暗号化（スライド p.210）](images/14_p210_sse_kms.png)

| 観点 | 内容 |
|---|---|
| **鍵** | **AWS KMS（Key Management Service）が扱い・管理する鍵** |
| **KMS の利点** | **ユーザーによる制御** + **CloudTrail による鍵使用の監査** |
| **暗号化の場所** | **サーバー側** |
| **必須のヘッダー** | **`"x-amz-server-side-encryption": "aws:kms"`** |

### SSE-KMS の制限

> 参照ページ: p.211

![SSE-KMS の制限：Users ↔ S3 Bucket ↔ KMS Key（スライド p.211）](images/14_p211_sse_kms_limitation.png)

- SSE-KMS を使うと **KMS の制限（limits）**の影響を受けることがある

| 操作 | 呼び出される KMS API |
|---|---|
| **アップロード** | **GenerateDataKey** |
| **ダウンロード** | **Decrypt** |

| KMS のクォータ | 内容 |
|---|---|
| **カウント対象** | 上記の API 呼び出しは **KMS の秒間クォータ**にカウントされる |
| **値** | リージョンにより **5500、10000、30000 req/s** |
| **引き上げ** | **Service Quotas Console** でリクエストできる |

### SSE-C

> 参照ページ: p.212

![SSE-C：User がファイルと鍵を HTTPS でアップロードし、Amazon S3 内で Client-Provided Key により暗号化（スライド p.212）](images/14_p212_sse_c.png)

| 観点 | 内容 |
|---|---|
| **鍵** | **AWS の外部で顧客が完全に管理する鍵** |
| **暗号化の場所** | **サーバー側** |
| **鍵の保存** | Amazon S3 は提供された暗号化キーを**保存しない** |
| **通信** | **HTTPS の使用が必須** |
| **鍵の渡し方** | **すべての HTTP リクエストで HTTP ヘッダーに含めて**渡す必要がある |

### クライアント側暗号化（Client-Side Encryption）

> 参照ページ: p.213

![クライアント側暗号化：File + Client Key で暗号化してから Amazon S3 にアップロード（スライド p.213）](images/14_p213_client_side_encryption.png)

| 観点 | 内容 |
|---|---|
| **使うもの** | **Amazon S3 Client-Side Encryption Library** などのクライアントライブラリ |
| **Amazon S3 へ送る前** | クライアントが**自分でデータを暗号化**する必要がある |
| **Amazon S3 から取得するとき** | クライアントが**自分でデータを復号**する必要がある |
| **鍵と暗号化サイクル** | **顧客が完全に管理**する |

### 転送中の暗号化（SSL/TLS）

> 参照ページ: p.214

- 転送中の暗号化（Encryption in flight）は **SSL/TLS** とも呼ばれる

| Amazon S3 が公開する 2 つのエンドポイント | 暗号化 | 補足 |
|---|---|---|
| **HTTP Endpoint** | 暗号化なし | – |
| **HTTPS Endpoint** | 転送中の暗号化あり | **推奨**。**SSE-C では必須**。ほとんどのクライアントはデフォルトでこちらを使う |

### 転送中の暗号化を強制する（aws:SecureTransport）

> 参照ページ: p.215

![aws:SecureTransport による転送中の暗号化の強制：http は拒否、https は許可（スライド p.215）](images/14_p215_force_encryption_in_transit.png)

- バケットポリシーで、**`aws:SecureTransport` が `false`**（= HTTPS でない）のリクエストを **Deny** する
- スライドのバケットポリシー例：

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Deny",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "arn:aws:s3:::my-bucket/*",
            "Condition": {
                "Bool": {
                    "aws:SecureTransport": "false"
                }
            }
        }
    ]
}
```

## S3 のデフォルト暗号化（S3 Default Encryption）

> 参照ページ: p.216

### デフォルト暗号化とバケットポリシー

> 参照ページ: p.216

```mermaid
flowchart LR
    R["PUT リクエスト"] --> BP["Bucket Policy<br/>先に評価"]
    BP --> DE["Default Encryption<br/>SSE-S3"]
```

※ スライドの文章から作成した図（スライドに図はありません）

- S3 バケットに保存される新しいオブジェクトには、**SSE-S3 暗号化が自動的に適用**される
- 任意で、**バケットポリシーで「暗号化を強制」**し、暗号化ヘッダー（**SSE-KMS** または **SSE-C**）のない S3 オブジェクトの PUT API 呼び出しを拒否できる
- **注意: バケットポリシーは「Default Encryption」より前に評価される**

#### バケットポリシー例（スライドより）

> 参照ページ: p.216

SSE-KMS ヘッダーが `aws:kms` でない PUT を拒否：

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Deny",
            "Action": "s3:PutObject",
            "Principal": "*",
            "Resource": "arn:aws:s3:::my-bucket/*",
            "Condition": {
                "StringNotEquals": {
                    "s3:x-amz-server-side-encryption": "aws:kms"
                }
            }
        }
    ]
}
```

SSE-C のアルゴリズムヘッダーがない（Null が true）PUT を拒否：

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Deny",
            "Action": "s3:PutObject",
            "Principal": "*",
            "Resource": "arn:aws:s3:::my-bucket/*",
            "Condition": {
                "Null": {
                    "s3:x-amz-server-side-encryption-customer-algorithm": "true"
                }
            }
        }
    ]
}
```

## S3 アクセスログ（S3 Access Logs）

> 参照ページ: p.217–218

### S3 アクセスログの概要

> 参照ページ: p.217

![S3 アクセスログ：My-bucket へのリクエストを Logging Bucket に記録（スライド p.217）](images/14_p217_s3_access_logs.png)

| 観点 | 内容 |
|---|---|
| **目的** | **監査目的**で、S3 バケットへのすべてのアクセスをログに残したい場合に使う |
| **記録対象** | S3 へのあらゆるリクエスト（**どのアカウントからでも、許可・拒否を問わず**） |
| **保存先** | **別の S3 バケット**。**同じ AWS リージョン**にある必要がある |
| **ログの活用** | データ分析ツールで分析できる |
| **ログ形式** | https://docs.aws.amazon.com/AmazonS3/latest/dev/LogFormat.html |

### 注意：ロギングループ

> 参照ページ: p.218

![ロギングループ：App Bucket と Logging Bucket を同じバケットにした場合（スライド p.218）](images/14_p218_logging_loop.png)

- **ログ保存先バケットを監視対象バケットと同じにしない**
- **ロギングループ**が発生し、バケットが**指数関数的に増大**する

## S3 アクセスポイント（S3 Access Points）

> 参照ページ: p.219–220

### S3 Access Points の概要

> 参照ページ: p.219

![S3 Access Points：部門ごとの Access Point とポリシー（スライド p.219）](images/14_p219_s3_access_points.png)

- Access Points は **S3 バケットのセキュリティ管理を簡素化**する

| 各 Access Point が持つもの | 内容 |
|---|---|
| **独自の DNS 名** | **Internet Origin** または **VPC Origin** |
| **アクセスポイントポリシー** | バケットポリシーに類似。**大規模にセキュリティを管理**できる |

### VPC Origin

> 参照ページ: p.220

![Access Point VPC Origin：VPC 内の EC2 Instance → VPC Endpoint → Access Point → S3 Bucket（スライド p.220）](images/14_p220_access_point_vpc_origin.png)

- アクセスポイントを **VPC 内からのみアクセス可能**に定義できる
- アクセスポイントにアクセスするには **VPC Endpoint** を作成する必要がある（**Gateway** または **Interface Endpoint**）
- **VPC Endpoint Policy** で、**対象バケットと Access Point の両方へのアクセスを許可**する必要がある
- スライドの VPC Endpoint Policy 例：

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Principal": "*",
            "Action": [
                "s3:GetObject"
            ],
            "Effect": "Allow",
            "Resource": [
                "arn:aws:s3:::awsexamplebucket1/*",
                "arn:aws:s3:us-west-2:123456789012:accesspoint/example-vpc-ap/object/*"
            ]
        }
    ]
}
```
