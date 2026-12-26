# Amazon QuickSight

> 参照ページ: p.530–541

## QuickSight とは

> 参照ページ: p.530

| 観点 | 内容 |
|---|---|
| **種類** | 高速で使いやすい、クラウドベースの**ビジネス分析サービス** |
| **対象ユーザー** | 組織の**すべての従業員** |
| **できること** | **可視化**の作成<br/>**ページ分割レポート**（paginated reports）の作成<br/>**アドホック分析**の実行<br/>検出された**異常のアラート**の受信<br/>データからのビジネスインサイトの素早い獲得 |
| **利用環境** | **いつでも、どのデバイスでも**（ブラウザー、モバイル） |
| **運用** | **サーバーレス** |

## データソース（QuickSight Data Sources）

> 参照ページ: p.531

- **Redshift**、**Aurora / RDS**、**Athena**、**OpenSearch**、**IoT Analytics**、**EC2 でホストしたデータベース**
- **ファイル**（**S3 またはオンプレミス**）：Excel、CSV、TSV、common または extended log format
- データ準備機能（data preparation）では、**限定的な ETL** ができる

## SPICE

> 参照ページ: p.532

- データセットは **SPICE** にインポートされる

| 観点 | 内容 |
|---|---|
| **正式名称** | **S**uper-fast, **P**arallel, **I**n-memory **C**alculation **E**ngine |
| **仕組み** | **列指向ストレージ**、**インメモリ**、**マシンコード生成** |
| **効果** | 大規模データセットに対する**インタラクティブなクエリを高速化**する |
| **容量** | **ユーザーごとに 10 GB** |
| **可用性 / 耐久性** | **高い** |
| **スケール** | **数十万人のユーザー**までスケールする |

| 課題 | 対策 | 制限 |
|---|---|---|
| **direct query mode**（Athena に直接クエリ）ではタイムアウトしてしまうような大規模クエリ | **SPICE で高速化できる** | ただし、SPICE へのデータのインポートに **30 分を超える**時間がかかる場合は、**SPICE でもタイムアウトする** |

## ユースケースとアンチパターン

> 参照ページ: p.533–534

### ユースケース（QuickSight Use Cases）

> 参照ページ: p.533

| ユースケース | 内容 |
|---|---|
| **アドホックな探索** | データのインタラクティブな探索 / 可視化 |
| **ダッシュボードと KPI** | – |
| **データの分析 / 可視化** | **S3 のログ**、オンプレミスのデータベース、AWS（RDS、Redshift、Athena、S3）、**SaaS アプリケーション**（Salesforce など）、任意の **JDBC/ODBC** データソース |

### アンチパターン（QuickSight Anti-Patterns）

> 参照ページ: p.534

| 避けるべき用途 | 代わりに使うもの |
|---|---|
| **ETL** | **Glue**（QuickSight でも**一部の変換**はできる） |

## セキュリティ（QuickSight Security）

> 参照ページ: p.535–536

| 観点 | 内容 |
|---|---|
| **多要素認証（MFA）** | アカウントで利用する |
| **VPC 接続（VPC connectivity）** | **QuickSight の IP アドレス範囲**を、データベースの **Security Groups** に追加する |
| **行レベルセキュリティ（Row-level security）** | 利用できる。2021 年に**列レベルセキュリティ**（Column-level security、CLS）も追加された（CLS は **Enterprise edition のみ**） |
| **プライベート VPC アクセス** | **Elastic Network Interface**、**AWS Direct Connect** |
| **リソースアクセス（Resource access）** | QuickSight に **Athena / S3 / 自分の S3 バケット**の使用が**許可されていることを必ず確認**する。QuickSight コンソールで管理できる（Manage QuickSight / Security & Permissions） |
| **データアクセス（Data access）** | **IAM ポリシー**を作成し、特定の QuickSight ユーザーがアクセスできる **S3 のデータを制限**できる |

## Redshift / RDS へのクロスリージョン・クロスアカウント接続

> 参照ページ: p.537–540

### QuickSight + Redshift のセキュリティ

> 参照ページ: p.537

| 課題 | 対策 |
|---|---|
| デフォルトでは、QuickSight は**自身と同じリージョン**に保存されたデータに**しかアクセスできない**。QuickSight と Redshift が別のリージョンにあると問題になる | **新しい Security Group** を作成し、そのリージョンの **QuickSight サーバーの IP 範囲**からのアクセスを許可する**インバウンドルール**を設定する |

- 注意: **AWS リージョンをまたぐように設定した VPC では解決できない**
- IP 範囲の一覧：https://docs.aws.amazon.com/quicksight/latest/user/regions.html

### 別の方法：プライベートサブネットと ENI（Enterprise Edition）

> 参照ページ: p.538

![プライベートサブネットに配置した QuickSight の ENI（スライド p.538）](images/03_p538_eni_private_subnet.png)

| 手順 | 内容 |
|---|---|
| 1 | VPC に**プライベートサブネット**を作成する |
| 2 | **Elastic Network Interface** を使って、QuickSight をそのサブネットに配置する（**Enterprise Edition が必要なのはこの部分**） |

- **クロスアカウントアクセス**も可能にできる

### ピアリング接続（Peering connection）

> 参照ページ: p.539

![QuickSight とデータソースのピアリング接続（スライド p.539）](images/03_p539_vpc_peering.png)

- 自分のプライベートサブネットと、**データがある別のプライベートサブネット**の間に**ピアリング接続**を作成できる
- **クロスアカウントアクセス**でも使える

### クロスアカウントの接続方法

> 参照ページ: p.540

| 方法 | 内容 |
|---|---|
| **AWS Transit Gateway** | サブネットを接続できる。ただし**同じ組織（org）かつ同じリージョン**でなければならない。別の方法として、**異なるリージョンの Transit Gateway 同士をピアリング**できる |
| **AWS PrivateLink** | サブネットを接続する |
| **VPC sharing** | サブネットを接続する |

![AWS Transit Gateway による接続（スライド p.540）](images/03_p540_transit_gateway.png)

![VPC sharing による接続（スライド p.540）](images/03_p540_vpc_sharing.png)

## ユーザー管理（QuickSight User Management）

> 参照ページ: p.541

| 観点 | 内容 |
|---|---|
| **ユーザーの定義** | **IAM** または**メールでのサインアップ** |
| **Active Directory コネクタ** | **Enterprise Edition のみ**。キーは**すべて AWS が管理**し、**顧客が用意したキーは使えない**。必要に応じて **IAM** でセキュリティアクセスを調整できる |
