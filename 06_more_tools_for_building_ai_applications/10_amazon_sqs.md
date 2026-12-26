# Amazon SQS

> 参照ページ: p.397–404

## キューとは（What's a queue?）

> 参照ページ: p.397

![Producer、SQS Queue、Consumer の関係（スライド p.397）](images/10_p397_what_is_a_queue.png)

## Standard Queue

> 参照ページ: p.398

- 最も古くからある提供形態（10 年以上）
- **フルマネージド**で、**アプリケーションの疎結合化（decouple）**に使う

| 項目 | 値 |
|---|---|
| **スループット、キュー内のメッセージ数** | **無制限** |
| **メッセージの保持期間** | デフォルト **4 日**、最大 **14 日** |
| **レイテンシー** | 低い（publish と receive で **10 ms 未満**） |
| **メッセージサイズ** | 送信 1 件あたり最大 **1,024 KB** |
| **重複** | メッセージが**重複することがある**（**at least once delivery**、まれに発生） |
| **順序** | **順序が入れ替わることがある**（**best effort ordering**） |

## メッセージの送信（Producing Messages）

> 参照ページ: p.399

![SQS へのメッセージ送信（スライド p.399）](images/10_p399_producing_messages.png)

| 観点 | 内容 |
|---|---|
| **送信方法** | SDK（**SendMessage API**） |
| **永続化** | **Consumer が削除するまで** SQS に保持される（保持期間はデフォルト 4 日、最大 14 日） |
| **例** | 処理する注文を送信する：Order id、Customer id、任意の属性 |
| **スループット** | SQS standard は無制限 |

## メッセージの受信（Consuming Messages）

> 参照ページ: p.400

![Consumer によるメッセージの受信と削除（スライド p.400）](images/10_p400_consuming_messages.png)

| ステップ | 内容 |
|---|---|
| **1. ポーリング** | Consumer（EC2 インスタンス、サーバー、AWS Lambda で実行）が SQS をポーリングする。**一度に最大 10 件**受信する |
| **2. 処理** | メッセージを処理する（例：RDS データベースに挿入） |
| **3. 削除** | **DeleteMessage API** でメッセージを削除する |

## 複数の EC2 インスタンスを Consumer にする

> 参照ページ: p.401

![複数の EC2 インスタンスによるポーリング（スライド p.401）](images/10_p401_multiple_consumers.png)

| 観点 | 内容 |
|---|---|
| **処理** | Consumer はメッセージを**並列に**受信して処理する |
| **配信と順序** | **at least once delivery**、**best-effort ordering** |
| **削除** | Consumer は**処理した後に**メッセージを削除する |
| **スケーリング** | Consumer を**水平スケーリング**して処理のスループットを改善できる |

## SQS と Auto Scaling Group（ASG）

> 参照ページ: p.402

![キューの長さに基づく Auto Scaling（スライド p.402）](images/10_p402_sqs_with_asg.png)

## アプリケーション層の疎結合化

> 参照ページ: p.403

![フロントエンドとバックエンドを SQS で疎結合にする構成（スライド p.403）](images/10_p403_decouple_tiers.png)

## セキュリティ

> 参照ページ: p.404

| 観点 | 内容 |
|---|---|
| **転送中の暗号化** | **HTTPS API** |
| **保管時の暗号化** | **KMS キー** |
| **クライアント側の暗号化** | クライアントが自分で暗号化 / 復号したい場合に使う |
| **アクセス制御** | **IAM ポリシー**で SQS API へのアクセスを制御する |
| **SQS Access Policies**（S3 バケットポリシーに似ている） | SQS キューへの**クロスアカウントアクセス**や、**他のサービス（SNS、S3 など）にキューへの書き込みを許可**する場合に便利 |
