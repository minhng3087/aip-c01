# Amazon VPC と AWS PrivateLink

> 参照ページ: p.510–522

## VPC、サブネット、Internet Gateway、NAT Gateway

> 参照ページ: p.510–513

### VPC の試験範囲（Crash Course）

> 参照ページ: p.510

| 試験レベル | 必要な知識 |
|---|---|
| AWS Certified Solutions Architect Associate、AWS Certified SysOps Administrator | VPC を**深く**理解しておくべき |
| **AWS Certified Developer** | VPC、サブネット、Internet Gateways、NAT Gateways<br/>Security Groups、Network ACL（NACL）、VPC Flow Logs<br/>VPC Peering、VPC Endpoints<br/>Site to Site VPN、Direct Connect |

- スライドは**概要のみ**で、試験での出題は **1～2 問未満**とされている

### VPC とサブネットの基礎（VPC & Subnets Primer）

> 参照ページ: p.511

![VPC、パブリックサブネット、プライベートサブネット（スライド p.511）](images/12_p511_vpc_and_subnets.png)

| 要素 | 内容 |
|---|---|
| **VPC** | リソースをデプロイするための**プライベートネットワーク**（**リージョン**のリソース） |
| **Subnets** | VPC 内のネットワークを**分割**する（**アベイラビリティーゾーン**のリソース） |
| **Public subnet** | インターネットから**アクセスできる**サブネット |
| **Private subnet** | インターネットから**アクセスできない**サブネット |
| **Route Tables** | **インターネットへのアクセス**と**サブネット間のアクセス**を定義する |

### VPC の構成図（VPC Diagram）

> 参照ページ: p.512

![VPC の構成図（スライド p.512）](images/12_p512_vpc_diagram.png)

### Internet Gateway と NAT Gateway

> 参照ページ: p.513

![Internet Gateway と NAT Gateway（スライド p.513）](images/12_p513_igw_and_nat.png)

| 要素 | 内容 |
|---|---|
| **Internet Gateways** | VPC のインスタンスがインターネットに接続できるようにする。**パブリックサブネット**は Internet Gateway への**ルートを持つ** |
| **NAT Gateways**（**AWS が管理**）/ **NAT Instances**（**自分で管理**） | **プライベートサブネット**のインスタンスが、**プライベートのまま**インターネットにアクセスできるようにする |

## NACL、Security Groups、VPC Flow Logs

> 参照ページ: p.514–516

### Network ACL と Security Groups

> 参照ページ: p.514

![NACL と Security Group の位置（スライド p.514）](images/12_p514_nacl_and_security_group.png)

| 観点 | **NACL（Network ACL）** | **Security Groups** |
|---|---|---|
| **役割** | **サブネット**との間のトラフィックを制御するファイアウォール | **ENI / EC2 インスタンス**との間のトラフィックを制御するファイアウォール |
| **ルールの種類** | **ALLOW と DENY** | **ALLOW のみ** |
| **アタッチ先** | **サブネット**レベル | – |
| **ルールに含められるもの** | **IP アドレスのみ** | **IP アドレスと他の Security Groups** |

### Network ACLs と Security Groups の比較

> 参照ページ: p.515

| 観点 | **Security Group** | **Network ACL** |
|---|---|---|
| **動作レベル** | **インスタンス**レベル | **サブネット**レベル |
| **対応ルール** | 許可ルール**のみ** | 許可ルールと拒否ルール |
| **状態管理** | **ステートフル**（stateful）：戻りのトラフィックは、ルールに関係なく**自動的に許可**される | **ステートレス**（stateless）：戻りのトラフィックは、ルールで**明示的に許可する必要がある** |
| **ルールの評価** | **すべてのルールを評価**してから、トラフィックを許可するか決める | **番号順にルールを処理**して、トラフィックを許可するか決める |
| **適用範囲** | インスタンスの起動時に Security Group を指定するか、後からインスタンスに関連付けた場合**のみ**適用される | 関連付けたサブネット内の**すべてのインスタンスに自動的に適用**される（そのため、ユーザーによる Security Group の指定に頼る必要がない） |

- 出典：https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Security.html#VPC_Security_Comparison

### VPC Flow Logs

> 参照ページ: p.516

| 観点 | 内容 |
|---|---|
| **役割** | インターフェイスに入る **IP トラフィックの情報**をキャプチャする |
| **種類** | **VPC** Flow Logs、**Subnet** Flow Logs、**Elastic Network Interface** Flow Logs |
| **用途** | **接続問題の監視とトラブルシューティング**（例：サブネットからインターネット、サブネット間、インターネットからサブネット） |
| **AWS が管理するインターフェイス** | こちらのネットワーク情報もキャプチャする：Elastic Load Balancers、ElastiCache、RDS、Aurora など |
| **データの送信先** | **S3**、**CloudWatch Logs**、**Kinesis Data Firehose** |

## VPC Peering、Endpoints、VPN、Direct Connect

> 参照ページ: p.517–519

### VPC Peering

> 参照ページ: p.517

![3 つの VPC 間の VPC Peering（スライド p.517）](images/12_p517_vpc_peering.png)

| 観点 | 内容 |
|---|---|
| **役割** | AWS のネットワークを使って **2 つの VPC をプライベートに接続**し、**同じネットワークにあるかのように**動作させる |
| **条件** | **CIDR（IP アドレス範囲）が重複していてはならない** |
| **推移性** | **推移的ではない（not transitive）**。互いに通信する必要がある **VPC ごとに接続を確立**しなければならない |

### VPC Endpoints

> 参照ページ: p.518

![VPC Endpoint Gateway と VPC Endpoint Interface（スライド p.518）](images/12_p518_vpc_endpoints.png)

| 観点 | 内容 |
|---|---|
| **役割** | パブリックな www ネットワークの代わりに、**プライベートネットワーク**で AWS サービスに接続できる |
| **利点** | AWS サービスへのアクセスで、**セキュリティが強化**され、**レイテンシーが下がる** |
| **利用範囲** | **自分の VPC 内でのみ**使う |

| 種類 | 対象サービス |
|---|---|
| **VPC Endpoint Gateway** | **S3 と DynamoDB** |
| **VPC Endpoint Interface** | **ほとんどのサービス**（S3 と DynamoDB を含む） |

### Site to Site VPN と Direct Connect

> 参照ページ: p.519

![Site-to-Site VPN と Direct Connect（スライド p.519）](images/12_p519_vpn_and_direct_connect.png)

| 観点 | **Site to Site VPN** | **Direct Connect（DX）** |
|---|---|---|
| **接続** | **オンプレミスの VPN** を AWS に接続する | オンプレミスと AWS の間に**物理的な接続**を確立する |
| **経路** | **パブリックインターネット**を経由する | **プライベートネットワーク**を経由する |
| **接続の性質** | **自動的に暗号化**される | **プライベート、安全、高速** |
| **確立までの期間** | – | **少なくとも 1 か月**かかる |

## VPC チートシートとまとめ（VPC Cheat Sheet & Closing Comments）

> 参照ページ: p.520

| 用語 | 要点 |
|---|---|
| **VPC** | Virtual Private Cloud |
| **Subnets** | **AZ に紐づく**、VPC のネットワークの区画 |
| **Internet Gateway** | **VPC レベル**で、インターネットアクセスを提供する |
| **NAT Gateway / Instances** | **プライベートサブネット**にインターネットアクセスを与える |
| **NACL** | **ステートレス**。インバウンドとアウトバウンドの**サブネット**のルール |
| **Security Groups** | **ステートフル**。**EC2 インスタンスレベルまたは ENI** で動作する |
| **VPC Peering** | **IP 範囲が重複しない** 2 つの VPC を接続する。**推移的ではない** |
| **VPC Endpoints** | VPC 内で、AWS サービスへの**プライベートアクセス**を提供する |
| **VPC Flow Logs** | ネットワークトラフィックのログ |
| **Site to Site VPN** | オンプレミス DC と AWS の間の、**パブリックインターネット経由**の VPN |
| **Direct Connect** | AWS への**直接のプライベート接続** |

## AWS PrivateLink（VPC Endpoint Services）

> 参照ページ: p.522

![AWS PrivateLink の構成（スライド p.522）](images/12_p522_privatelink.png)

| 観点 | 内容 |
|---|---|
| **役割** | **数千の VPC** にサービスを公開する、**最も安全でスケーラブルな方法** |
| **不要なもの** | VPC Peering、Internet Gateway、NAT、Route Tables など |
| **必要なもの** | **Network Load Balancer**（サービス側の VPC）と **ENI**（顧客側の VPC） |
