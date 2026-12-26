# AWS Access Keys・CLI・SDK

> 参照ページ: p.581–584

## AWS へのアクセス方法

> 参照ページ: p.581

| アクセス方法 | 保護の方法 |
|---|---|
| **AWS Management Console** | **パスワード + MFA** |
| **AWS Command Line Interface（CLI）** | **access keys** |
| **AWS Software Developer Kit（SDK）**：コード用 | **access keys** |

## Access Keys

> 参照ページ: p.581–582

| 観点 | 内容 |
|---|---|
| **生成方法** | **AWS Console** で生成する |
| **管理** | ユーザーが**自分の access keys を自分で管理**する |
| **Access Key ID** | **ユーザー名**に相当 |
| **Secret Access Key** | **パスワード**に相当 |

![Access keys の管理画面の例（スライド p.582）](images/02_p582_access_keys_console.png)

| 項目 | 値の例（架空のもの） |
|---|---|
| Access key ID | `AKIASK4E37PV4983d6C` |
| Secret Access Key | `AZPN3zojWozWCndIjhB0Unh8239a1bzbzO5fqqkZq` |

- 注意: **access keys はパスワードと同じく秘密情報。共有してはいけない**

## AWS CLI とは

> 参照ページ: p.583

| 観点 | 内容 |
|---|---|
| **役割** | コマンドラインシェルのコマンドで AWS サービスを操作するツール |
| **API へのアクセス** | AWS サービスの**パブリック API に直接アクセス**できる |
| **自動化** | リソースを管理する**スクリプト**を開発できる |
| **公開形態** | **オープンソース**（https://github.com/aws/aws-cli ） |
| **位置づけ** | AWS Management Console の**代替手段** |

![AWS CLI のコマンド実行例（スライド p.583）](images/02_p583_aws_cli_example.png)

## AWS SDK とは

> 参照ページ: p.584

![アプリケーションに組み込まれた AWS SDK（スライド p.584）](images/02_p584_aws_sdk_in_application.png)

| 観点 | 内容 |
|---|---|
| **正式名称** | AWS Software Development Kit |
| **種類** | **言語別の API**（ライブラリの集まり） |
| **役割** | AWS サービスに**プログラムから**アクセスし、管理できる |
| **使い方** | **アプリケーションに組み込む** |
| **SDK の対応言語** | JavaScript、Python、PHP、.NET、Ruby、Java、Go、Node.js、C++ |
| **Mobile SDK** | Android、iOS など |
| **IoT Device SDK** | Embedded C、Arduino など |
| **例** | **AWS CLI は AWS SDK for Python の上に構築されている** |
