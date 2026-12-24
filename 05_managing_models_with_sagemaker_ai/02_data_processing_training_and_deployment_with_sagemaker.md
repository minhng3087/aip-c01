# SageMaker によるデータ処理・トレーニング・デプロイ（Data Processing, Training, and Deployment with SageMaker）

> 参照ページ: p.308–313

## SageMaker のトレーニングとデプロイの構成

> 参照ページ: p.308

![SageMaker Training & Deployment の構成（スライド p.308）](images/02_p308_sagemaker_training_and_deployment.png)

## SageMaker Notebooks によるプロセスの制御

> 参照ページ: p.309

![SageMaker Notebook の画面（スライド p.309）](images/02_p309_sagemaker_notebook.png)

| 観点 | 内容 |
|---|---|
| **起動方法** | **EC2 上の Notebook Instances** をコンソールから起動する |
| **データ** | **S3 のデータ**にアクセスできる |
| **ライブラリ / フレームワーク** | **Scikit_learn、Spark、Tensorflow** |
| **モデル** | **多様な組み込みモデル（built-in models）** |
| **トレーニング** | **トレーニングインスタンス**を起動できる |
| **デプロイ** | トレーニング済みモデルを**デプロイ**し、大規模に予測できる |

## SageMaker コンソールによる制御

> 参照ページ: p.310

![SageMaker コンソールの Training jobs 画面（スライド p.310）](images/02_p310_sagemaker_console_training_jobs.png)

- **SageMaker コンソール**からもプロセスを制御できる

## SageMaker でのデータ準備（Data prep）

> 参照ページ: p.311

| 観点 | 内容 |
|---|---|
| **データの取得元** | 通常は **S3**。**Athena、EMR、Redshift、Amazon Keyspaces DB** からも取り込める |
| **S3 データの理想的なフォーマット** | アルゴリズムによって異なる：多くの場合 **RecordIO / Protobuf** |
| **Apache Spark** | SageMaker と統合されている |
| **ノートブックで使えるライブラリ** | **Scikit_learn、numpy、pandas** をすべて利用できる |

## SageMaker Processing

> 参照ページ: p.312

![SageMaker Processing の構成（スライド p.312）](images/02_p312_sagemaker_processing.png)

| Processing jobs の処理 | 内容 |
|---|---|
| **1. 入力** | **S3 からデータをコピー**する |
| **2. 処理** | **処理用コンテナ（processing container）**を起動する。コンテナは **SageMaker 組み込み**または**ユーザー提供** |
| **3. 出力** | 処理済みデータを **S3 に出力**する |

## トレーニング済みモデルのデプロイ（Deploying Trained Models）

> 参照ページ: p.313

```mermaid
flowchart TB
    M["トレーニング済みモデル"] -->|"保存"| S["Amazon S3"]
    S --> P["Persistent endpoint<br/>（永続的なエンドポイント）"]
    S --> B["SageMaker Batch Transform"]
    class S storage
    class P,B ml
    classDef storage fill:#3F8624,stroke:#2a5a18,color:#fff
    classDef ml fill:#01A88D,stroke:#016b5a,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

| デプロイ方法（2 つ） | 用途 |
|---|---|
| **Persistent endpoint** | **個別の予測**を**オンデマンド**で行う |
| **SageMaker Batch Transform** | **データセット全体**の予測を得る |

| その他の便利なオプション | 用途 |
|---|---|
| **Inference Pipelines** | より複雑な処理 |
| **SageMaker Neo** | **エッジデバイス**へのデプロイ |
| **Elastic Inference** | **ディープラーニングモデルの高速化** |
| **Automatic scaling** | 必要に応じてエンドポイント数を増やす |
| **Shadow Testing** | 新しいモデルを**現在デプロイ中のモデル**と比較評価し、エラーを検出する |
