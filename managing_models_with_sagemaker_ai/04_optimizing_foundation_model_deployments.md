# 基盤モデルのデプロイの最適化（Optimizing Foundation Model Deployments）

> 参照ページ: p.317–319

## エンドポイントの種類と Bedrock 経由のデプロイ

> 参照ページ: p.317

![SageMaker multi-model endpoint（スライド p.317）](images/04_p317_multi_model_endpoint.png)

- **SageMaker AI** は **single-model** と **multi-model endpoints** を提供する
  - より一般的には **multi-container endpoints**
  - 各エンドポイントは **deployment guardrails、VPC、ネットワーク分離（network isolation）**に対応
- **SageMaker AI でモデルをトレーニング / チューニング**し、**Bedrock 経由でデプロイ**できる
  - これには **Bedrock Custom Model Import** を使う
  - 推論が**サーバーレス**になる
- **SageMaker AI Inference Components**
  - **モデルごとに独自のスケーリングポリシー**を持てる

## スケーリングとモデルサーバー

> 参照ページ: p.318

- **Cross-region inference profiles**
  - **Bedrock 上のエンドポイント**向け
- **EC2 Auto Scaling Groups**
  - **SageMaker AI エンドポイントの前段でロードバランシング**
- SageMaker AI で使える**モデルサーバー**：

| モデルサーバー | 補足 |
|---|---|
| **TorchServe** | |
| **DJL Serving（Deep Java Library）** | - **Deep Learning Containers**<br>- DJL は **Amazon が作成**したため、**試験に出やすい** |
| **Triton Inference Server** | |

## 非同期推論・モデル圧縮・早すぎる最適化の回避

> 参照ページ: p.319

```mermaid
flowchart TB
    MC["モデル圧縮<br/>（Model compression）"] --> Q["Quantization<br/>（モデルの重み）"]
    MC --> P["Pruning"]
    MC --> KD["Knowledge distillation"]
```

※ スライドの文章から作成した図（スライドに図はありません）

- **レイテンシーが重要でない**場合は**非同期推論（asynchronous inference）**を使う
  - **SageMaker AI async endpoints**
  - **SNS / SQS** による独自のキュー
- **モデル圧縮（Model compression）**
  - **Quantization（量子化）**（モデルの重み）
  - **Pruning（枝刈り）**
  - **Knowledge distillation（知識蒸留）**：**大きいモデルから小さいモデル**をトレーニングする
- **早すぎる最適化を避ける**
  - **性能、コスト、リソース使用率**を測定する
  - **存在しない問題を解決しようとしない**
