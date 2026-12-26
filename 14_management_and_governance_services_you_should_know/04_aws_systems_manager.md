# AWS Systems Manager（Session Manager・Parameter Store）

> 参照ページ: p.616–619

## AWS Systems Manager

> 参照ページ: p.616–617

### Systems Manager（SSM）の基本

> 参照ページ: p.616

| 観点 | 内容 |
|---|---|
| **役割** | **EC2 とオンプレミス**のシステムを大規模に管理するのを助ける。**ハイブリッド**な AWS サービスの 1 つ |
| **得られる情報** | インフラの状態に関する**運用上のインサイト** |
| **構成** | **10 以上の製品**からなるスイート |
| **対応 OS** | Linux、Windows、MacOS、Raspberry Pi OS（Raspbian） |

最も重要な機能：

| 機能 | 内容 |
|---|---|
| **パッチ適用の自動化** | **コンプライアンスを強化するため**に、パッチ適用を自動化する |
| **コマンドの実行** | **サーバー群（fleet）全体**に対してコマンドを実行する |
| **SSM Parameter Store** | パラメータ設定を保存する |

### Systems Manager の仕組み

> 参照ページ: p.617

![SSM と SSM Agent（スライド p.617）](images/04_p617_ssm_agent.png)

| 観点 | 内容 |
|---|---|
| **SSM Agent のインストール** | 制御対象のシステムに **SSM Agent をインストールする必要がある** |
| **デフォルトでインストール済み** | **Amazon Linux AMI** と、**一部の Ubuntu AMI** |
| **SSM Agent でできること** | サーバーに対する**コマンドの実行**、**パッチ適用**、**設定** |

- 注意: インスタンスを SSM で制御できない場合、**おそらく SSM Agent の問題**

## AWS Systems Manager - Session Manager

> 参照ページ: p.618

![Session Manager の構成（スライド p.618）](images/04_p618_session_manager.png)

| 観点 | 内容 |
|---|---|
| **役割** | **EC2 とオンプレミスサーバー**で**セキュアシェル**を開始できる |
| **不要なもの** | **SSH アクセス、踏み台ホスト（bastion hosts）、SSH キー** |
| **ポート** | **ポート 22 も不要**（セキュリティが向上する） |
| **対応 OS** | Linux、macOS、Windows |
| **セッションログの送信先** | **S3** または **CloudWatch Logs** |

## AWS Systems Manager - Parameter Store

> 参照ページ: p.619

![Parameter Store の構成（スライド p.619）](images/04_p619_parameter_store.png)

| 観点 | 内容 |
|---|---|
| **役割** | **設定とシークレットの安全な保存場所** |
| **保存するもの** | API キー、パスワード、設定など |
| **特徴** | **サーバーレス**、スケーラブル、耐久性が高い、SDK が使いやすい |
| **アクセス制御** | **IAM** でアクセス権限を制御する |
| **バージョン管理と暗号化** | **バージョン追跡**と**暗号化（任意）** |
