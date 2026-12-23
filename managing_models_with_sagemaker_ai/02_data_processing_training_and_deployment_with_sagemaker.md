# SageMaker によるデータ処理・トレーニング・デプロイ（Data Processing, Training, and Deployment with SageMaker）

> 参照ページ: p.308–313

## SageMaker のトレーニングとデプロイの構成

> 参照ページ: p.308

![SageMaker Training & Deployment の構成（スライド p.308）](images/02_p308_sagemaker_training_and_deployment.png)

## SageMaker Notebooks によるプロセスの制御

> 参照ページ: p.309

![SageMaker Notebook の画面（スライド p.309）](images/02_p309_sagemaker_notebook.png)

- **EC2 上の Notebook Instances** をコンソールから起動する
  - **S3 のデータ**にアクセスできる
  - **Scikit_learn、Spark、Tensorflow**
  - **多様な組み込みモデル（built-in models）**
  - **トレーニングインスタンス**を起動できる
  - トレーニング済みモデルを**デプロイ**し、大規模に予測できる

## SageMaker コンソールによる制御

> 参照ページ: p.310

![SageMaker コンソールの Training jobs 画面（スライド p.310）](images/02_p310_sagemaker_console_training_jobs.png)

- **SageMaker コンソール**からもプロセスを制御できる

## SageMaker でのデータ準備（Data prep）

> 参照ページ: p.311

- データは通常 **S3** から取得する
  - 理想的なフォーマットはアルゴリズムによって異なる：多くの場合 **RecordIO / Protobuf**
- **Athena、EMR、Redshift、Amazon Keyspaces DB** からも取り込める
- **Apache Spark** は SageMaker と統合されている
- ノートブック内で **Scikit_learn、numpy、pandas** をすべて利用できる

## SageMaker Processing

> 参照ページ: p.312

![SageMaker Processing の構成（スライド p.312）](images/02_p312_sagemaker_processing.png)

- **Processing jobs**
  - **S3 からデータをコピー**する
  - **処理用コンテナ（processing container）**を起動する
    - **SageMaker 組み込み**または**ユーザー提供**のコンテナ
  - 処理済みデータを **S3 に出力**する

## トレーニング済みモデルのデプロイ（Deploying Trained Models）

> 参照ページ: p.313

- トレーニング済みモデルを **S3 に保存**する
- デプロイ方法は 2 つ：

| 方法 | 用途 |
|---|---|
| **永続的なエンドポイント（Persistent endpoint）** | 個別の予測を**オンデマンド**で行う |
| **SageMaker Batch Transform** | **データセット全体**の予測を得る |

- その他の便利なオプション：
  - **Inference Pipelines**：より複雑な処理向け
  - **SageMaker Neo**：**エッジデバイス**へのデプロイ向け
  - **Elastic Inference**：**ディープラーニングモデルの高速化**
  - **Automatic scaling**：必要に応じてエンドポイント数を増やす
  - **Shadow Testing**：新しいモデルを**現在デプロイ中のモデル**と比較評価し、エラーを検出する
