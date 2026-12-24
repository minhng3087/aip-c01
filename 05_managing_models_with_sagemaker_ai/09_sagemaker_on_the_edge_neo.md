# エッジでの SageMaker（SageMaker on the Edge / Neo）

> 参照ページ: p.337–338

## SageMaker Neo

> 参照ページ: p.337

| 観点 | 内容 |
|---|---|
| **コンセプト** | **一度トレーニングすれば、どこでも実行できる（Train once, run anywhere）** |
| **エッジデバイス** | **ARM、Intel、Nvidia** のプロセッサ。あらゆるものに組み込める（例：車） |
| **最適化** | **特定のデバイス向けにコードを最適化**する：**Tensorflow、MXNet、PyTorch、ONNX、XGBoost、DarkNet、Keras** |
| **構成要素** | **コンパイラ（compiler）**と**ランタイム（runtime）** |

## Neo と AWS IoT Greengrass

> 参照ページ: p.338

```mermaid
flowchart TB
    N["Neo でコンパイルしたモデル"] --> H["HTTPS エンドポイント<br/>（C5, M5, M4, P3, P2 インスタンス）"]
    N --> G["AWS IoT Greengrass"]
    G --> E["実際のエッジデバイス"]
```

※ スライドの文章から作成した図（スライドに図はありません）

| デプロイ先 | ポイント |
|---|---|
| **HTTPS エンドポイント** | - **C5、M5、M4、P3、P2** インスタンスでホスト<br>- **コンパイル時と同じインスタンスタイプ**でなければならない |
| **AWS IoT Greengrass** | - モデルを**実際のエッジデバイス**に届ける方法<br>- クラウドでトレーニングしたモデルを使い、**ローカルデータでエッジ推論**<br>- **Lambda inference applications** を使う |
