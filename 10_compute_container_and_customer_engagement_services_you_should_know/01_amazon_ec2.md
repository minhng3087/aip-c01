# Amazon EC2

> 参照ページ: p.550–553

## Amazon EC2 とは

> 参照ページ: p.550

```mermaid
flowchart TB
    E["Amazon EC2<br/>主な機能"] --> VM["EC2<br/>仮想マシンのレンタル"]
    E --> EBS["EBS<br/>仮想ドライブへのデータ保存"]
    E --> ELB["ELB<br/>複数マシンへの負荷分散"]
    E --> ASG["Auto Scaling group（ASG）<br/>サービスのスケーリング"]
    class E,VM,ASG compute
    class EBS storage
    class ELB network
    classDef compute fill:#ED7100,stroke:#9a4a00,color:#fff
    classDef storage fill:#3F8624,stroke:#2a5a18,color:#fff
    classDef network fill:#7B2FBE,stroke:#4e1d7a,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

| 観点 | 内容 |
|---|---|
| **正式名称** | EC2 = **Elastic Compute Cloud** |
| **サービス形態** | **IaaS（Infrastructure as a Service）** |
| **位置づけ** | AWS で最もよく使われるサービスの 1 つ。クラウドの仕組みを理解するうえで EC2 の知識は不可欠 |

## EC2 のサイズと構成オプション

> 参照ページ: p.551

| 項目 | 選択肢・内容 |
|---|---|
| **OS** | Linux、Windows、Mac OS |
| **CPU** | 計算能力とコア数 |
| **RAM** | メモリ容量 |
| **ストレージ容量：ネットワーク接続型** | **EBS、EFS** |
| **ストレージ容量：ハードウェア** | **EC2 Instance Store** |
| **ネットワークカード** | カードの速度、Public IP address |
| **ファイアウォールルール** | **security group** |
| **ブートストラップスクリプト**（初回起動時の構成） | **EC2 User Data** |

## EC2 User Data

> 参照ページ: p.552

| 観点 | 内容 |
|---|---|
| **役割** | EC2 User Data スクリプトでインスタンスを**ブートストラップ**できる（bootstrapping = マシンの起動時にコマンドを実行すること） |
| **実行タイミング** | インスタンスの**初回起動時に 1 回だけ** |
| **実行ユーザー** | **root ユーザー** |
| **自動化する起動時タスクの例** | 更新プログラムのインストール、ソフトウェアのインストール、インターネットからの共通ファイルのダウンロードなど（思いつく作業は何でも自動化できる） |

## ハンズオン：Linux の EC2 インスタンスの起動

> 参照ページ: p.553

- AWS Console を使って最初の仮想サーバーを起動し、各種パラメータの概要をつかむ
- Web サーバーは **EC2 User Data** を使って起動される
- インスタンスの**開始**（start）・**停止**（stop）・**終了**（terminate）の方法を学ぶ
