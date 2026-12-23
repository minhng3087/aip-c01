# SageMaker Ground Truth

> 参照ページ: p.321–325

## Ground Truth とは

> 参照ページ: p.321

![Ground Truth のラベリングタスクの種類（スライド p.321）](images/05_p321_ground_truth_labeling_tasks.png)

- **トレーニングデータがまったくなく**、まず**人間が生成**しなければならない場合がある
- 例：**画像分類モデル**のトレーニング
  - ニューラルネットワークをトレーニングする前に、誰かが大量の画像に「何の画像か」を**タグ付け**する必要がある
- **Ground Truth** は、トレーニング用に**データにラベルを付ける人間（ラベラー）を管理**する

## 人間によるラベリング以上の機能

> 参照ページ: p.322

```mermaid
flowchart LR
    RD["Raw data"] --> LM["Learning model"]
    LM -->|"Ambiguous data"| HL["Human labelers"]
    HL --> LM
```

- Ground Truth は、人間が画像にラベルを付けるにつれて**独自のモデルを作成**する
- このモデルが学習するにつれ、**モデルが確信を持てない画像だけ**が人間のラベラーに送られる
- これにより**ラベリングジョブのコストを 70% 削減**できる

## 人間のラベラーは誰か

> 参照ページ: p.323

- **Mechanical Turk**
- **自社の社内チーム**
- **専門のラベリング会社**

## Ground Truth Plus

> 参照ページ: p.324

![Ground Truth Plus の Request a pilot 画面（スライド p.324）](images/05_p324_ground_truth_plus_request_pilot.png)

- **ターンキーソリューション**
- 「**AWS の専門家チーム**」がワークフローとラベラーのチームを管理する
  - 利用者は**受付フォーム（intake form）**に記入する
  - AWS 側から連絡があり、**価格について相談**する
- 進捗は **Ground Truth Plus Project Portal** で追跡する
- 完了したら**ラベル付きデータを S3 から取得**する

## トレーニングラベルを生成するその他の方法

> 参照ページ: p.325

| 方法 | 内容 |
|---|---|
| **Rekognition** | - **画像認識**の AWS サービス<br>- 画像を**自動分類**する |
| **Comprehend** | - **テキスト分析とトピックモデリング**の AWS サービス<br>- テキストを**トピック、感情（sentiment）**で自動分類する |
| その他 | 役立ちそうな**事前学習済みモデル**や**教師なし手法** |
