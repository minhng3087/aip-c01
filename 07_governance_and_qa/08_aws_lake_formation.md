# AWS Lake Formation

> 参照ページ: p.462–469

## AWS Lake Formation の基本

> 参照ページ: p.462–468

### Lake Formation とは

> 参照ページ: p.462–463

![Lake Formation とデータソース、S3 Data Lake、分析サービスの関係（スライド p.463）](images/08_p463_lake_formation_overview.png)

| 観点 | 内容 |
|---|---|
| **役割** | 「**セキュアなデータレイクを数日で簡単にセットアップ**できる」サービス |
| **基盤** | **Glue の上に構築**されている |
| **できること** | データのロードとデータフローの監視、パーティションの設定、暗号化とキーの管理、変換ジョブの定義と監視、**アクセス制御**、**監査** |

### 料金

> 参照ページ: p.464

| 対象 | 料金 |
|---|---|
| **Lake Formation 自体** | **無料** |
| **基盤となるサービス**（Glue、S3、EMR、Athena、Redshift） | **料金が発生する** |

### データレイクの構築手順

> 参照ページ: p.465

![データレイクの構築手順（スライド p.465）](images/08_p465_building_data_lake.png)

### 押さえておきたい詳細（The Finer Points）

> 参照ページ: p.466

| 観点 | 内容 |
|---|---|
| **クロスアカウント権限：受信者** | **data lake administrator** として設定されていることが必須 |
| **クロスアカウント権限：組織外のアカウント** | **AWS Resource Access Manager** を使える |
| **クロスアカウント権限：IAM** | クロスアカウントアクセスのための **IAM 権限** |
| **manifests** | Athena または Redshift のクエリでは**サポートされない** |
| **暗号化された data catalogs** | **KMS 暗号化キーに対する IAM 権限が必要** |
| **blueprints と workflows の作成** | **IAM 権限が必要** |

### Governed Tables とセキュリティ

> 参照ページ: p.467

| 機能 | 内容 |
|---|---|
| **Governed Tables** | **複数のテーブルにまたがる ACID トランザクション**をサポートする、新しい種類の S3 テーブル |
| **Governed Tables の制約** | governed の選択は**後から変更できない** |
| **Governed Tables の対応範囲** | **ストリーミングデータ（Kinesis）**にも対応し、**Athena** でクエリできる |
| **ストレージの最適化** | **Automatic Compaction** による |
| **きめ細かなアクセス制御** | **行レベルとセルレベルのセキュリティ**。governed テーブルと S3 テーブルの**両方**で使える |

- 注意: 上記の機能には、**使用量に応じた追加料金**が発生する

### データ権限（Data Permissions）

> 参照ページ: p.468

![Lake Formation の Grant Permissions 画面（スライド p.468）](images/08_p468_grant_permissions.png)

| 観点 | 内容 |
|---|---|
| **紐付け先** | **IAM ユーザー / ロール、SAML、外部の AWS アカウント** |
| **policy tags** | **データベース、テーブル、列**に対して使える |
| **権限の選択** | テーブルまたは列に対して**特定の権限**を選択できる |

## Lake Formation の Data Filters

> 参照ページ: p.469

![Create data filter 画面（スライド p.469）](images/08_p469_create_data_filter.png)

| セキュリティのレベル | 列 | 行 |
|---|---|---|
| **行レベル** | すべての列（All columns） | **行フィルター** |
| **列レベル** | **特定の列** | すべての行（All rows） |
| **セルレベル** | **特定の列** | **特定の行** |

| 観点 | 内容 |
|---|---|
| **適用のタイミング** | テーブルに **SELECT 権限**を付与するとき |
| **作成方法** | **コンソール**、または **CreateDataCellsFilter API** |
