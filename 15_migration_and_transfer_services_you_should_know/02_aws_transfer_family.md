# AWS Transfer Family

> 参照ページ: p.624–625

## AWS Transfer Family の基本

> 参照ページ: p.624

- **FTP プロトコル**を使って **Amazon S3 または Amazon EFS** との間でファイルを転送（送受信）する**フルマネージドサービス**

| 対応プロトコル | 正式名称 |
|---|---|
| **AWS Transfer for FTP** | File Transfer Protocol（FTP） |
| **AWS Transfer for FTPS** | File Transfer Protocol over SSL（FTPS） |
| **AWS Transfer for SFTP** | Secure File Transfer Protocol（SFTP） |

| 観点 | 内容 |
|---|---|
| **インフラ** | マネージド、スケーラブル、信頼性が高い、**高可用性（multi-AZ）** |
| **料金** | **プロビジョニングしたエンドポイントの時間単位の料金** + **データ転送量（GB）** |
| **認証情報** | ユーザーの認証情報を**サービス内で保存・管理**する |
| **既存の認証システムとの統合** | **Microsoft Active Directory**、**LDAP**、Okta、**Amazon Cognito**、カスタム |
| **用途** | ファイル共有、公開データセット、CRM、ERP など |

## AWS Transfer Family の構成

> 参照ページ: p.625

![AWS Transfer Family の構成（スライド p.625）](images/02_p625_transfer_family.png)

- 注意: **AWS Transfer for FTP は VPC 内でのみ**使用できる
