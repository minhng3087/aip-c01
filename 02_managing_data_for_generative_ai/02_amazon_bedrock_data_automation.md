# Amazon Bedrock Data Automation（Amazon Bedrock Data Automation）

> 参照ページ: p.82–91

## Bedrock Data Automation（BDA）とは

> 参照ページ: p.83

![運転免許証の画像から BDA が構造化テキストを抽出する例（スライド p.83）](images/02_p83_bda_driver_license_extraction.png)

- 上：運転免許証（NEW JERSEY AUTO DRIVER LICENSE）の画像
- 下：抽出結果。`# NEW JERSEY`、`# AUTO DRIVER LICENSE` が見出しになり、DL・DOB・ISS・EXP・CLASS D などの項目が表形式で並ぶ

- ほぼ**あらゆるもの（pretty much anything）から構造化データを抽出**する
  - **マルチモーダル（multi-modal）**
  - 対象：**ドキュメント、画像、動画、音声**
- 主な用途：

| 用途 | 内容 |
|---|---|
| データ準備 | **ベクトルストア / Knowledge Base（KB）向けのデータ準備** |
| **Intelligent Document Processing（IDP）** | インテリジェントな文書処理 |
| 動画の分析 | シーンの要約、露骨なコンテンツの識別、動画内テキストの抽出、広告の検出 |

## BDA の基本概念

> 参照ページ: p.84

```mermaid
flowchart LR
    A["API: InvokeDataAutomationAsync"] --> B["Project<br/>出力設定を保存"]
    B --> C["Blueprint<br/>ドキュメント種別 A"]
    B --> D["Blueprint<br/>ドキュメント種別 B"]
```

※ スライドの文章から作成した図（スライドに図はありません）

| 概念 | 内容 |
|---|---|
| **Standard Output** | ファイルをそのまま渡すと、BDA が出力形式を推測する。ドキュメントならおそらく **JSON**、音声なら**文字起こし（transcript）**など |
| **Custom Output** | ドキュメント・音声・画像では出力をカスタマイズできる。抽出したい内容を正確に指定する |
| **Blueprint** | 抽出したいフィールドを指定するもの。**標準の Blueprint（例：US Driver License）**を使うことも、独自に定義することもできる |
| **Project** | 出力設定（output configurations）を保存できる。1 つの Project に**ドキュメント種別ごとの複数の Blueprint** を含められる |

- API から BDA を起動するには、Project を指定して **InvokeDataAutomationAsync** を呼び出す

## BDA のドキュメント処理

> 参照ページ: p.86

| 項目 | 内容 |
|---|---|
| 入力形式 | **PDF、TIFF、JPEG、PNG、DOCX** |
| 出力形式 | **JSON** または **JSON + ファイル** |
| 追加ファイルの例 | 表の **CSV**、全体のテキスト抽出、**Markdown** |
| 構造化出力 | **HTML や CSV** による構造化出力も可能 |
| 粒度（granularity） | **ページ単位、要素単位（element-level、デフォルト）、単語単位**から選択 |
| レベルごとのオプション | **バウンディングボックス（bounding boxes）**と**生成要約（generative summaries）**をレベルごとに有効化できる |

- 前述の「チャンク分割を改善するために非構造化データを構造化する」話題と関連し、BDA は**それをより簡単に行う方法**である
- スライドの例：W-2（Wage and Tax Statement）の書類画像

## BDA の画像処理

> 参照ページ: p.87

- 入力形式：**JPEG、PNG**
- 生成される情報（**すべて JSON**）：
  - 画像の要約 / キャプション
  - **IAB Taxonomy**（Interactive Advertising Bureau）
  - 検出されたロゴ
  - 画像内のテキスト
  - **コンテンツモデレーション（content moderation）**

## BDA の動画処理

> 参照ページ: p.88

- 入力形式：**MP4、MOV、AVI、MKV、WEBM**
- 抽出される情報（**すべて JSON**）：
  - 動画全体の要約
  - **チャプターごとの要約**（つまり、動画を分割することもできる）
  - **IAB Taxonomy**
  - 文字起こし（transcript）
  - 動画内のテキスト
  - 検出されたロゴ
  - コンテンツモデレーション

## BDA の音声処理

> 参照ページ: p.89

- 入力形式：**AMR、FLAC、M4A、MP3、Ogg、WAV**（さまざまな言語に対応）
- 抽出される情報（**すべて JSON**）：
  - ファイルの要約
  - 完全な文字起こし
  - 文字起こし内の**話者（Speaker）とチャネル（Channel）のラベル付け**
  - **トピックごとの分割**
  - コンテンツモデレーション

### メディア別の比較

> 参照ページ: p.86–89

| メディア | 入力形式 | 主な出力 |
|---|---|---|
| ドキュメント | PDF、TIFF、JPEG、PNG、DOCX | JSON / JSON + ファイル（CSV、Markdown など） |
| 画像 | JPEG、PNG | 要約・キャプション、IAB Taxonomy、ロゴ、テキスト、モデレーション |
| 動画 | MP4、MOV、AVI、MKV、WEBM | 全体要約、チャプター要約、IAB Taxonomy、文字起こし、テキスト、ロゴ、モデレーション |
| 音声 | AMR、FLAC、M4A、MP3、Ogg、WAV | 要約、文字起こし、話者・チャネルのラベル、トピック分割、モデレーション |

## Custom Output 用の BDA Blueprint

> 参照ページ: p.90

![パスポートの画像と Blueprint の抽出フィールド一覧（スライド p.90）](images/02_p90_bda_passport_blueprint.png)

- Blueprint で定義できる要素：

| 要素 | 内容 |
|---|---|
| **Basic fields** | **明示的（explicit）**または**暗黙的（implicit、変換あり）** |
| **Table fields** | 表形式のフィールド |
| **Groups** | フィールドを整理するためのグループ |
| **Custom types** | 例：city、street、zip などから構成される「address」 |

- **プロンプトだけから Blueprint を作成する**こともできる
- 一般的なドキュメント種別向けに、**既存の Blueprint が多数**用意されている
- スライドのスクリーンショット例：パスポート（Modality: Document）から抽出するフィールド一覧（Extractions 12 件）

| Field name | Extraction type | Type |
|---|---|---|
| authority | Explicit | String |
| date_of_birth | Inferred | String |
| date_of_issue | Inferred | String |
| document_number | Explicit | String |
| expiration_date | Inferred | String |
| mrz_code | Explicit | String |
| name（given_name、last_name を含む） | Explicit | NameDetails |
| passport_type | Explicit | String |
| place_of_birth | Explicit | String |
| sex | Explicit | String |

## BDA Blueprint の用途

> 参照ページ: p.91

| 用途 | 内容 |
|---|---|
| **Classification（分類）** | ドキュメントのクラスと説明を使い、この Blueprint に合致するドキュメントを**自動分類**する |
| **Extraction（抽出）** | **表形式のデータからでも**特定のフィールドを抽出できる |
| **Normalization（正規化）** | **Key Normalization**：同じデータの異なる名前に対応する<br/>**Value Normalization**：一貫した形式・データ型で抽出する |
| **Transformation（変換）** | データフィールドを**分割・再構成**できる |
| **Validation（検証）** | データの正確性を確保する（指定範囲内か、想定サイズか など） |

![音声向け Blueprint のフィールド定義画面（スライド p.91）](images/02_p91_bda_audio_blueprint_fields.png)

- スライドのスクリーンショット例：音声（Modality: Audio）向けの Blueprint のフィールド定義（Connected Blueprint: bpa-example-1、Fields 4 件）

| Field name | Type | Extraction type |
|---|---|---|
| customer_issue | String | Inferred |
| customer_name | String | Explicit |
| resolution_status | String | Inferred |
| vehicle_information | Custom | - |
| make（vehicle_information 内） | String | Explicit |
| model（vehicle_information 内） | String | Explicit |
| year（vehicle_information 内） | String | Explicit |
