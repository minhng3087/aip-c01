# 暗号化の基礎（Encryption 101）

> 参照ページ: p.492–494

## 転送中の暗号化（Encryption in flight：TLS / SSL）

> 参照ページ: p.492

```mermaid
flowchart TB
    subgraph CL["Client"]
        C["Client"] -->|"Username: admin<br/>Password: supersecret"| E["TLS Encryption"]
    end
    subgraph SV["Server"]
        D["TLS Decryption"] -->|"Username: admin<br/>Password: supersecret"| W["HTTPS Website"]
    end
    E -->|"aGVsbG8gd29ybGQgZWh…"| D
```

| 観点 | 内容 |
|---|---|
| **タイミング** | **送信前に暗号化**し、**受信後に復号**する |
| **TLS 証明書** | 暗号化を助ける（**HTTPS**） |
| **効果** | **MITM**（中間者攻撃、man in the middle attack）が**起こり得ないことを保証**する |

## 保管時のサーバー側暗号化（Server-side encryption at rest）

> 参照ページ: p.493

![サーバー側暗号化の流れ（スライド p.493）](images/06_p493_server_side_encryption.png)

| 観点 | 内容 |
|---|---|
| **暗号化** | **サーバーがデータを受信した後**に行う |
| **復号** | データを**送信する前**に行う |
| **保存の形** | キー（通常は **data key**）を使い、暗号化した形で保存する |
| **キーの管理** | 暗号化 / 復号キーは**どこかで管理する必要があり**、**サーバーがそのキーにアクセスできなければならない** |

## クライアント側暗号化（Client-side encryption）

> 参照ページ: p.494

![クライアント側暗号化の流れ（スライド p.494）](images/06_p494_client_side_encryption.png)

| 観点 | 内容 |
|---|---|
| **暗号化** | **クライアント**が行う。**サーバーが復号することはない** |
| **復号** | データを**受信するクライアント**が行う |
| **サーバーによる復号** | サーバーはデータを**復号できないようにすべき** |
| **使える手法** | **Envelope Encryption** を活用することもできる |
