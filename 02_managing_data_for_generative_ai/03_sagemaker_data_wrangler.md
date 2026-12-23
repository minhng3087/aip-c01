# SageMaker Data Wrangler（SageMaker Data Wrangler）

> 参照ページ: p.92–101

## SageMaker Data Wrangler の概要

> 参照ページ: p.92

- 機械学習用のデータを準備するための**ビジュアルインターフェース**（**SageMaker Studio** 内で利用）
- 主な機能：

| 機能 | 内容 |
|---|---|
| データのインポート | Import data |
| データの可視化 | Visualize data |
| データの変換 | **300 以上の変換**から選択できる。**pandas、PySpark、PySpark SQL** による独自のカスタム変換も組み込める |
| **Quick Model** | 自分のデータでモデルを学習し、その結果を測定する |

## Data Wrangler の注目すべき機能

> 参照ページ: p.93

| 機能 | 内容 |
|---|---|
| 画像データの変換 | 画像のリサイズ、強調（enhance）、破損（corrupt）など |
| データのバランス調整 | **ランダムオーバーサンプリング、アンダーサンプリング、SMOTE** |
| 欠損データの補完 | Impute missing data |
| 外れ値の処理 | Handle outliers |
| 次元削減 | **PCA** |

## Data Wrangler のデータソースと出力先

> 参照ページ: p.94

![Data Wrangler のデータソースと出力先（スライド p.94）](images/03_p94_data_wrangler_sources.png)

| 区分 | サービス |
|---|---|
| データソース | **Amazon S3、Amazon Athena、Amazon Redshift、AWS Lake Formation、Amazon SageMaker Feature Store、JDBC（Databricks、SaaS）** |
| 出力先（notebook 経由） | **Amazon SageMaker Processing、Amazon SageMaker Pipelines、Amazon SageMaker Feature Store** |

## Data Wrangler の操作画面（スクリーンショット）

> 参照ページ: p.95–100

- SageMaker Studio の data flow（例：titanic.flow）には **Import / Prepare / Analyze / Export** のタブがある

### データのインポート

> 参照ページ: p.95

![Data Wrangler の Import 画面（スライド p.95）](images/03_p95_import_data.png)

- S3 からデータセットをインポートする画面
- サポートされるファイル形式：**CSV と Parquet**（画面の説明文より）
- 設定項目：Name、URI、File type（csv）、Add header to table、Enable sampling

### データのプレビュー

> 参照ページ: p.96

![Data Wrangler の Configure types 画面（スライド p.96）](images/03_p96_preview_data.png)

- **Configure types** 画面：列ごとにデータ型を設定する
- 画面上の型の例：Long、String、Float

### データの可視化

> 参照ページ: p.97

![Data Wrangler の Create Analysis（Histogram）画面（スライド p.97）](images/03_p97_visualize_data.png)

- Analyze タブの **Create Analysis** 画面
- 例：**Histogram**「Survived vs Age」（X axis: Age、Color by: Sex、Facet by: Survived）

### データの変換

> 参照ページ: p.98

![Data Wrangler の Encode categorical 変換画面（スライド p.98）](images/03_p98_transform_data.png)

- Prepare タブで変換を追加する画面
- 例：**Encode categorical** で Pclass 列を **One-hot encode** する（出力列 Pclass_1 / Pclass_2 / Pclass_3）
- 変換の一覧には **Custom formula** なども表示されている

### Quick Model

> 参照ページ: p.99

![Data Wrangler の Quick Model 画面（スライド p.99）](images/03_p99_quick_model.png)

- Analyze タブで Chart に **Quick Model** を選び、Label（例：Survived）を指定する
- 結果として列ごとの**重要度（importance）**のグラフが表示される
- 画面の例：「Model achieved a 0.749 f1 on a test set.」

### データフローのエクスポート

> 参照ページ: p.100

![Data Wrangler の Export data flow 画面（スライド p.100）](images/03_p100_export_data_flow.png)

- エクスポートする data flow のステップを選び、エクスポート方法を選択する
- 画面の data flow：Source - sampled（S3: titanic-train.csv）→ Data types（Transform: titanic-train.csv）→ Steps

| エクスポート方法 | 内容（画面の説明） |
|---|---|
| **Processing Job** | processing job を起動する Jupyter Notebook をエクスポート |
| **Pipeline** | data flow で Pipeline を作成する Jupyter Notebook をエクスポート |
| **Python Code** | data flow を Python コードとしてエクスポート |
| **Feature Store** | Feature Store の feature group を作成し、オフラインまたはオンラインの feature store に特徴量を追加する Jupyter Notebook をエクスポート |

## Data Wrangler のトラブルシューティング

> 参照ページ: p.101

| 問題 | 対処 |
|---|---|
| 権限 | Studio ユーザーに適切な **IAM ロール**があることを確認する |
| データソースへのアクセス | データソースの権限で Data Wrangler のアクセスが許可されていることを確認する。**AmazonSageMakerFullAccess** ポリシーを追加する |
| **EC2 インスタンス制限** | 「The following instance type is not available…」エラーが出た場合、**クォータの引き上げ**を申請する必要がある場合がある |

- クォータの場所：**Service Quotas / Amazon SageMaker / Studio KernelGateway Apps running on ml.m5.4xlarge instance**
