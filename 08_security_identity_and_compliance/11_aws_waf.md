# AWS WAF（Web Application Firewall）

> 参照ページ: p.508–509

## AWS WAF とは

> 参照ページ: p.508

| 観点 | 内容 |
|---|---|
| **役割** | 一般的な Web の脆弱性攻撃（web exploits）から **Web アプリケーションを保護**する |
| **対象レイヤー** | **Layer 7 = HTTP**（対して Layer 4 = TCP/UDP） |
| **デプロイ先** | **Application Load Balancer**、**API Gateway**、**CloudFront**、**AppSync GraphQL API**、**Cognito User Pool** |

## Web ACL（Web Access Control List）

> 参照ページ: p.509

```mermaid
flowchart TB
    R["Rules"] -->|"Web ACL に定義する"| ACL["Web ACL"]
    RG["Rule group"] -->|"追加できる"| ACL
```

※ スライドの文章から作成した図（スライドに図はありません）

| ルール | 内容 |
|---|---|
| **IP Set** | **最大 10,000 個の IP アドレス**。それより多い場合は**複数の Rules** を使う |
| **HTTP ヘッダー、HTTP ボディ、URI 文字列** | 一般的な攻撃（**SQL インジェクション**、**クロスサイトスクリプティング（XSS）**）から保護する |
| **サイズ制約（Size constraints）** | – |
| **geo-match** | **国をブロック**する |
| **Rate-based rules** | イベントの発生回数を数える。**DDoS 対策**用 |

- Web ACL は**リージョン単位**（Regional）。ただし **CloudFront は例外**
- **rule group** は、**Web ACL に追加できる再利用可能なルールのセット**
