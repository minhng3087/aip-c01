# Amazon Bedrock Data Automation（Amazon Bedrock Data Automation）

> 参照ページ: p.82–91

## Bedrock Data Automation（BDA）とは

> 参照ページ: p.83

![運転免許証の画像から BDA が構造化テキストを抽出する例（スライド p.83）](images/02_p83_bda_driver_license_extraction.png)

| 観点 | 内容 |
|---|---|
| **役割** | ほぼ**あらゆるもの（pretty much anything）から構造化データを抽出**する |
| **対象** | **マルチモーダル（multi-modal）**：**ドキュメント、画像、動画、音声** |

| 主な用途 | 内容 |
|---|---|
| **データ準備** | **ベクトルストア / Knowledge Base（KB）向けのデータ準備** |
| **Intelligent Document Processing（IDP）** | インテリジェントな文書処理 |
| **動画の分析** | シーンの要約、露骨なコンテンツ（explicit content）の識別、動画内テキストの抽出、広告の検出 |

## BDA の基本概念

> 参照ページ: p.84

```mermaid
flowchart LR
    A["API: InvokeDataAutomationAsync"] --> B["Project<br/>出力設定を保存"]
    B --> C["Blueprint<br/>ドキュメント種別 A"]
    B --> D["Blueprint<br/>ドキュメント種別 B"]
```

※ スライドの文章から作成した図（スライドに図はありません）

| 観点 | Standard Output | Custom Output |
|---|---|---|
| **出力の決まり方** | ファイルをそのまま渡すだけで、BDA が希望の出力形式を**推測**する | **抽出したい内容を正確に指定**し、出力をカスタマイズできる |
| **対象・出力例** | ドキュメントなら**おそらく JSON**、音声なら**文字起こし（transcript）**など | **ドキュメント・音声・画像**が対象 |
| **Blueprint** | – | 抽出したい**フィールドを指定**するもの。**標準の Blueprint（例：US Driver License）**を使うことも、独自に定義することもできる |

| Project | 内容 |
|---|---|
| **役割** | 出力設定（output configurations）を保存できる |
| **Blueprint との関係** | 1 つの Project に、異なるドキュメント種別向けの**多数の Blueprint** を含められる |
| **API からの起動** | Project を指定して **InvokeDataAutomationAsync** を呼び出す必要がある |

## BDA のドキュメント処理

> 参照ページ: p.86

| 観点 | 内容 |
|---|---|
| **入力形式** | **PDF、TIFF、JPEG、PNG、DOCX**（スライドの画像例：W-2 Wage and Tax Statement） |
| **出力形式** | **JSON** または **JSON + ファイル** |
| **ファイルに含まれうるもの** | 表の **CSV**、全体のテキスト抽出、**Markdown** |
| **構造化出力** | **HTML と CSV** による構造化出力も可能。前述の「チャンク分割の改善のために非構造化データを構造化する」作業を、BDA なら**より簡単に**行える |
| **応答の粒度（granularity）** | **ページ単位、要素単位（element-level、デフォルト）、単語単位**から選択できる |
| **粒度レベルごとのオプション** | **バウンディングボックス（bounding boxes）**と**生成要約（generative summaries）**をレベルごとに有効化できる |

## BDA の画像処理

> 参照ページ: p.87

| 観点 | 内容 |
|---|---|
| **入力形式** | **JPEG、PNG** |
| **出力形式** | **すべて JSON** |
| **生成される情報** | 画像の要約 / キャプション<br/>**IAB Taxonomy**（Interactive Advertising Bureau）<br/>検出されたロゴ<br/>画像内のテキスト<br/>**コンテンツモデレーション（content moderation）** |

## BDA の動画処理

> 参照ページ: p.88

| 観点 | 内容 |
|---|---|
| **入力形式** | **MP4、MOV、AVI、MKV、WEBM** |
| **出力形式** | **すべて JSON** |
| **抽出される情報** | 動画全体の要約<br/>**チャプターごとの要約**（つまり、動画を分割することもできる）<br/>**IAB Taxonomy**<br/>文字起こし（transcript）<br/>動画内のテキスト<br/>検出されたロゴ<br/>コンテンツモデレーション |

## BDA の音声処理

> 参照ページ: p.89

| 観点 | 内容 |
|---|---|
| **入力形式** | **AMR、FLAC、M4A、MP3、Ogg、WAV**（さまざまな言語に対応） |
| **出力形式** | **すべて JSON** |
| **抽出される情報** | ファイルの要約<br/>完全な文字起こし<br/>文字起こし内の**話者（Speaker）とチャネル（Channel）のラベル付け**<br/>**トピックごとの分割**<br/>コンテンツモデレーション |

### メディア別の比較

> 参照ページ: p.86–89

| 出力される情報 | ドキュメント | 画像 | 動画 | 音声 |
|---|---|---|---|---|
| **要約** | あり（生成要約、レベルごとに有効化） | あり（要約 / キャプション） | あり（全体 + チャプターごと） | あり |
| **テキスト** | あり（全体のテキスト抽出） | あり（画像内） | あり（動画内） | – |
| **文字起こし** | – | – | あり | あり（話者・チャネルのラベル付き） |
| **内容の分割** | – | – | チャプター | トピック |
| **IAB Taxonomy** | – | あり | あり | – |
| **ロゴの検出** | – | あり | あり | – |
| **コンテンツモデレーション** | – | あり | あり | あり |
| **形式** | JSON または JSON + ファイル（HTML・CSV の構造化出力も可能） | JSON | JSON | JSON |

※ 「–」はスライドに記載がないことを示す

## Custom Output 用の BDA Blueprint

> 参照ページ: p.90

![パスポートの画像と Blueprint の抽出フィールド一覧（スライド p.90）](images/02_p90_bda_passport_blueprint.png)

| Blueprint の要素 | 内容 |
|---|---|
| **Basic fields** | **明示的（explicit）**または**暗黙的（implicit、変換あり）** |
| **Table fields** | 表形式のフィールド |
| **Groups** | フィールドを整理するためのグループ |
| **Custom types** | 例：city、street、zip などから構成される「address」 |

| Blueprint の用意のしかた | 内容 |
|---|---|
| **プロンプトから作成** | **プロンプトだけから**作成することもできる |
| **既存のものを利用** | 一般的なドキュメント種別向けに、**既存の Blueprint が多数**用意されている |

- 画面例のフィールド（パスポート、Modality: Document）：

| Field name | Extraction type | Type |
|---|---|---|
| authority | Explicit | String |
| date_of_birth | Inferred | String |
| date_of_issue | Inferred | String |
| document_number | Explicit | String |
| expiration_date | Inferred | String |
| mrz_code | Explicit | String |
| name | Explicit | NameDetails |
| given_name（name 内） | Explicit | String |
| last_name（name 内） | Explicit | String |
| passport_type | Explicit | String |
| place_of_birth | Explicit | String |
| sex | Explicit | String |

## BDA Blueprint の用途

> 参照ページ: p.91

| 用途 | 内容 |
|---|---|
| **Classification（分類）** | ドキュメントのクラスと説明を使い、この Blueprint に合致するドキュメントを**自動分類**できる |
| **Extraction（抽出）** | **表形式のデータからでも**特定のフィールドを抽出できる |
| **Normalization（正規化）** | **Key Normalization**：同じデータに付いた異なる名前に対応できる<br/>**Value Normalization**：一貫した形式・一貫したデータ型での抽出を保証できる |
| **Transformation（変換）** | データフィールドを**分割・再構成**できる |
| **Validation（検証）** | データの正確性を確保する（指定範囲内か、想定サイズか など） |

![音声向け Blueprint のフィールド定義画面（スライド p.91）](images/02_p91_bda_audio_blueprint_fields.png)

- 画面例のフィールド（音声、Modality: Audio、Blueprint 名: bpa-example-1）：

| Field name | Type | Extraction type |
|---|---|---|
| customer_issue | String | Inferred |
| customer_name | String | Explicit |
| resolution_status | String | Inferred |
| vehicle_information | Custom | - |
| make（vehicle_information 内） | String | Explicit |
| model（vehicle_information 内） | String | Explicit |
| year（vehicle_information 内） | String | Explicit |
