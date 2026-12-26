# Amazon Route 53

> 参照ページ: p.639–643

## Amazon Route 53 の基本

> 参照ページ: p.639

![Route 53 による名前解決（スライド p.639）](images/04_p639_route53_dns_query.png)

| 観点 | 内容 |
|---|---|
| **種類** | 高可用性、スケーラブル、フルマネージドの**権威（Authoritative）DNS** |
| **Authoritative の意味** | **利用者（自分）が DNS レコードを更新できる** |
| **Domain Registrar** | Route 53 は**ドメインレジストラ**でもある |
| **ヘルスチェック** | リソースの正常性を確認できる |
| **SLA** | **100% の可用性 SLA** を提供する**唯一の AWS サービス** |
| **名前の由来** | 53 は従来の **DNS ポート**を指す |

## レコード

> 参照ページ: p.640

- レコードは、ドメインのトラフィックを**どのようにルーティングするか**を定義する

| レコードに含まれる項目 | 内容 |
|---|---|
| **Domain / subdomain Name** | 例：example.com |
| **Record Type** | 例：A、AAAA |
| **Value** | 例：12.34.56.78 |
| **Routing Policy** | Route 53 が**クエリにどう応答するか** |
| **TTL** | レコードが **DNS リゾルバーにキャッシュされる時間** |

| 分類 | Route 53 が対応する DNS レコードタイプ |
|---|---|
| **必須知識**（must know） | **A / AAAA / CNAME / NS** |
| **上級**（advanced） | CAA / DS / MX / NAPTR / PTR / SOA / TXT / SPF / SRV |

## レコードタイプ

> 参照ページ: p.641

| タイプ | 内容 |
|---|---|
| **A** | ホスト名を **IPv4** にマッピングする |
| **AAAA** | ホスト名を **IPv6** にマッピングする |
| **CNAME** | ホスト名を**別のホスト名**にマッピングする。ターゲットは **A または AAAA レコードを持つドメイン名でなければならない** |
| **NS** | **Hosted Zone のネームサーバー**。ドメインのトラフィックのルーティング方法を制御する |

- 注意: DNS 名前空間の最上位ノード（**Zone Apex**）には **CNAME レコードを作成できない**。例：example.com には作成できないが、www.example.com には作成できる

## Hosted Zones

> 参照ページ: p.642–643

- **Hosted Zone** は、ドメインとそのサブドメインへのトラフィックのルーティング方法を定義する**レコードのコンテナ**

| 観点 | Public Hosted Zones | Private Hosted Zones |
|---|---|---|
| **レコードが指定する内容** | **インターネット**上でのトラフィックのルーティング方法 | **1 つ以上の VPC 内**でのトラフィックのルーティング方法 |
| **ドメイン名** | パブリックドメイン名 | プライベートドメイン名 |
| **例** | application1.mypublicdomain.com | application1.company.internal |

- 料金：Hosted Zone 1 つにつき**月額 $0.50**

![Public Hosted Zone と Private Hosted Zone（スライド p.643）](images/04_p643_public_private_hosted_zones.png)
