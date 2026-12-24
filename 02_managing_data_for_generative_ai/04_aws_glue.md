# AWS Glue（AWS Glue・Glue Studio・Glue Data Quality）

> 参照ページ: p.102–108

## AWS Glue（AWS Glue）

> 参照ページ: p.102–105

- サブタイトル：**テーブル定義と ETL（Table definitions and ETL）**（p.102）

### Glue とは

> 参照ページ: p.103

| 機能 | 内容 |
|---|---|
| **テーブル定義とスキーマの検出・定義** | **サーバーレス**で実行。対象は S3 の「**データレイク**」、RDS、Redshift、DynamoDB、その他ほとんどの SQL データベース |
| **カスタム ETL ジョブ** | **トリガー駆動・スケジュール・オンデマンド**で実行できる。**フルマネージド** |

### Glue Crawler / Data Catalog

> 参照ページ: p.104

![Glue Crawler / Data Catalog の構成図（スライド p.104）](images/04_p104_glue_crawler_data_catalog.png)

| 要素 | 内容 |
|---|---|
| **Glue crawler** | S3 のデータをスキャンし、**スキーマを作成**する。**定期的に実行**することもできる。**Glue Data Catalog** に内容を登録する（populate） |
| **Glue Data Catalog** | 保存するのは**テーブル定義だけ**。**元データは S3 に残ったまま** |
| **カタログ化の効果** | カタログ化すると、**非構造化データを構造化データのように扱える**<br/>利用できるサービス：**Redshift Spectrum、Athena、EMR、Quicksight** |

### Glue と S3 パーティション

> 参照ページ: p.105

```mermaid
flowchart TB
    D1["Device 1"] --- Y1["2018"]
    D1 --- Y2["2019"]
    D2["Device 2"] --- Y3["2018"]
    D2 --- Y4["2019"]
    Y1 --- M1["01 / 02 / ..."]
    Y2 --- M2["01 / 02 / ..."]
    Y3 --- M3["01 / 02 / ..."]
    Y4 --- M4["01 / 02 / ..."]
```

- Glue crawler は、**S3 データの整理のしかた**に基づいて**パーティションを抽出**する
- S3 データレイクを**どのようにクエリするか**を**事前に**考えておく（例：デバイスが 1 時間ごとにセンサーデータを送信する場合）

| 主なクエリ条件 | バケットの整理のしかた |
|---|---|
| **時間範囲**で主にクエリする | `yyyy/mm/dd/device` |
| **デバイス**で主にクエリする | `device/yyyy/mm/dd` |

## AWS Glue Studio（AWS Glue Studio）

> 参照ページ: p.106

### AWS Glue Studio の概要

> 参照ページ: p.106

- ETL ワークフローのための**ビジュアルインターフェイス**

| ビジュアルジョブエディター（Visual job editor） | 内容 |
|---|---|
| **ワークフロー** | 複雑なワークフロー向けに **DAG** を作成できる |
| **ソース** | **S3、Kinesis、Kafka、JDBC** など |
| **データの処理** | **変換（transform）／サンプリング（sample）／結合（join）** |
| **ターゲット** | **S3 または Glue Data Catalog** |
| **パーティション分割** | サポートする |

| ビジュアルジョブダッシュボード（Visual job dashboard） | 内容 |
|---|---|
| **表示内容** | 概要、ステータス、実行時間 |

### スライドの画面例（Visual job editor）

> 参照ページ: p.106

![Glue Studio の Visual job editor 画面（スライド p.106）](images/04_p106_glue_studio_visual_editor.png)

## Glue Data Quality（AWS Glue Data Quality）

> 参照ページ: p.107–108

### AWS Glue Data Quality の概要

> 参照ページ: p.107

![Glue ジョブの Evaluate Data Quality ノード（スライド p.107）](images/04_p107_evaluate_data_quality_job.png)

| 観点 | 内容 |
|---|---|
| **ルールの作成** | **手動で作成**することも、**自動で推奨（recommended）**させることもできる |
| **統合先** | **Glue ジョブ** |
| **記述言語** | **Data Quality Definition Language（DQDL）** |
| **結果の使い方** | **ジョブを失敗させる**、または **CloudWatch にレポートするだけ**にする |

### ルールセットと評価結果の画面例

> 参照ページ: p.108

![ルールセット RS1 の詳細画面と Data quality results 画面（スライド p.108）](images/04_p108_ruleset_and_results.png)

| ルールセット RS1 の項目 | 値 |
|---|---|
| **Description** | Created by Data Quality Rule Recommendation（ルール推奨機能で作成） |
| **Database / Table** | yyz-tickets / tickets |

- **Rules（DQDL）** の記述例（スライドに見えている範囲。以降は画像で切れている）：

```
Rules = [
    RowCount between 1021908 and 4087632,
    IsComplete "TAG_NUMBER_MASKED",
    ColumnLength "TAG_NUMBER_MASKED" between 6 and 9,
    IsComplete "DATE_OF_INFRACTION",
    StandardDeviation "DATE_OF_INFRACTION" between 324.19 and 358.31,
    ColumnValues "DATE_OF_INFRACTION" between 20180100 and 20181232,
    IsComplete "TICKET_DATE",
    ColumnLength "TICKET_DATE" = 10,
    IsComplete "TICKET_NUMBER",
    StandardDeviation "TICKET_NUMBER" between 16289083634.63 and 18003724017.22,
    ColumnValues "TICKET_NUMBER" between 10102501 and 80081081053,
    IsComplete "OFFICER",
    StandardDeviation "OFFICER" between 107.99 and 119.35,
    ColumnValues "OFFICER" <= 394,
```

| Data quality results | DQ status | Status detail（画像の端で切れている） |
|---|---|---|
| **RS1 全体** | **DQ failed** | Data quality score is 94.444… |
| **Rule_5**（StandardDeviation "DATE_OF_INFRACTION"） | **Rule failed** | Expected type of column D… |
| **Rule_6**（ColumnValues "DATE_OF_INFRACTION"） | **Rule failed** | Expected type of column D… |
| **それ以外の表示されているルール** | **Rule passed** | – |
