# 最小権限の原則（Principle of Least Privilege）

> 参照ページ: p.471

## 最小権限の原則とは

> 参照ページ: p.471

```mermaid
flowchart TB
    D["開発中<br/>広い権限から始める"] -->|"ワークロードに必要なサービスと操作が<br/>より正確にわかってきたら"| L["権限を絞り込む（lock down）"]
```

※ スライドの文章から作成した図（スライドに図はありません）

| 観点 | 内容 |
|---|---|
| **原則** | タスクの実行に**必要な権限だけ**を付与する |
| **IAM Access Analyzer** | **アクセスアクティビティ**に基づいて、**最小権限のポリシーを生成**できる |

## 最小権限ポリシーの例

> 参照ページ: p.471

| Sid | 許可する操作 | 対象の絞り込み |
|---|---|---|
| `AllowListBucket` | `s3:ListBucket` | 特定のバケット。さらに `Condition` で `data/reports/*` のプレフィックスに限定 |
| `AllowReadCSVFiles` | `s3:GetObject`、`s3:GetObjectVersion` | `data/reports/` 配下の `*.csv` |

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowListBucket",
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::my-specific-bucket",
      "Condition": {
        "StringLike": {
          "s3:prefix": "data/reports/*"
        }
      }
    },
    {
      "Sid": "AllowReadCSVFiles",
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:GetObjectVersion"
      ],
      "Resource": "arn:aws:s3:::my-specific-bucket/data/reports/*.csv"
    }
  ]
}
```
