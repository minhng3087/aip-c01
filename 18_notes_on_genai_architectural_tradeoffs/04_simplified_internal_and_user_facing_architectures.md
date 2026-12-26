# 社内向けと顧客向けの簡略化アーキテクチャ

> 参照ページ: p.662–663

## 例：社内法務 Q&A チャットボット

> 参照ページ: p.662

![社内法務 Q&A チャットボットの構成（スライド p.662）](images/04_p662_internal_legal_chatbot.png)

| 観点 | 内容 |
|---|---|
| **利用範囲** | **社内利用のみ**。そのため **CloudFront、WAF は考慮しない** |
| **Amazon Kendra** | ここでは Bedrock の検索（retrieval）に**適している**。理由は、法務に必要な**ドキュメントレベルのアクセス制御**と、**SharePoint との統合** |
| **Amazon Cognito** | **ユーザーを認証**する。**ユーザーコンテキストは Kendra に渡され**、auth に使われる |
| **Amazon Bedrock** | **Kendra を使った検索**と、**結果の生成**に使う |

## 例：顧客向けチャットボット

> 参照ページ: p.663

![顧客向けチャットボットの構成（スライド p.663）](images/04_p663_customer_facing_chatbot.png)

| 観点 | 内容 |
|---|---|
| **外部向けシステム** | **WAF、CloudFront、API Gateway が必要** |
| **AWS Lambda** | **OpenSearch のデータを参照**しながら **Bedrock を呼び出せる**。ここで他の DB クエリも行う場合がある |
| **Amazon Cognito** | **個人情報 / 非公開情報**が関わる場合は、Cognito も検討要素になる可能性がある |
| **Guardrails** | 要件によっては guardrails も関わる可能性がある |
| **取り込み（ingestion）** | 取り込みについても考える。例：S3 → EventBridge → Lambda → Bedrock（**埋め込み用**）→ OpenSearch（スライドでは「?」付きの案） |
