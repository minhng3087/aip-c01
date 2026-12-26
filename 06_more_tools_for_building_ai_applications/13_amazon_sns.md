# Amazon SNS

> 参照ページ: p.411–415

## Amazon SNS の基本

> 参照ページ: p.411–412

### 1 つのメッセージを多数の受信者に送る

> 参照ページ: p.411

![Direct integration と Pub / Sub の比較（スライド p.411）](images/13_p411_direct_vs_pub_sub.png)

### トピックとサブスクリプション

> 参照ページ: p.412

![SNS から Subscribers への publish（スライド p.412）](images/13_p412_sns_subscribers.png)

| 観点 | 内容 |
|---|---|
| **event producer** | メッセージを **1 つの SNS トピックにだけ**送信する |
| **event receivers（subscriptions）** | SNS トピックの通知を、必要な数だけいくつでも受信できる |
| **メッセージの配信** | 各サブスクライバーは**すべてのメッセージ**を受け取る（注意: メッセージを**フィルター**する新機能がある） |

| 項目 | 値 |
|---|---|
| **1 トピックあたりのサブスクリプション** | 最大 **12,500,000** |
| **トピック数の上限** | **100,000** |

## 多くの AWS サービスとの統合

> 参照ページ: p.413

![SNS に publish できる AWS サービス（スライド p.413）](images/13_p413_sns_publishers.png)

- **多くの AWS サービス**が、通知のために SNS へ**直接データを送信**できる

## publish の方法

> 参照ページ: p.414

| 観点 | Topic Publish | Direct Publish |
|---|---|---|
| **使う SDK** | SDK | **モバイルアプリ用 SDK** |
| **手順 1** | トピックを作成する | **platform application** を作成する |
| **手順 2** | サブスクリプションを 1 つ以上作成する | **platform endpoint** を作成する |
| **手順 3** | トピックに publish する | platform endpoint に publish する |
| **対応サービス** | – | Google GCM、Apple APNS、Amazon ADM など |

## セキュリティ

> 参照ページ: p.415

| 観点 | 内容 |
|---|---|
| **転送中の暗号化** | **HTTPS API** |
| **保管時の暗号化** | **KMS キー** |
| **クライアント側の暗号化** | クライアントが自分で暗号化 / 復号したい場合に使う |
| **アクセス制御** | **IAM ポリシー**で SNS API へのアクセスを制御する |
| **SNS Access Policies**（S3 バケットポリシーに似ている） | SNS トピックへの**クロスアカウントアクセス**や、**他のサービス（S3 など）にトピックへの書き込みを許可**する場合に便利 |
