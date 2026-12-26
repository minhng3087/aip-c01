# データマスキングとソルト（Data Masking and Key Salting）

> 参照ページ: p.472–475

## データマスキングと匿名化（Data Masking and Anonymization）

> 参照ページ: p.472–473

- 対象は **PII**（個人を特定できる情報）などの機密データ

### マスキング（Masking）

> 参照ページ: p.472

| 観点 | 内容 |
|---|---|
| **役割** | データを**難読化**（obfuscate）する |
| **例** | クレジットカード番号や社会保障番号の**下 4 桁以外**をマスクする、パスワードをマスクする |
| **対応サービス** | **Glue DataBrew**、**Redshift** |

クレジットカード番号を完全にマスクするマスキングポリシーの作成例：

```sql
--create a masking policy that fully masks the credit card number
CREATE MASKING POLICY mask_credit_card_full WITH (credit_card
VARCHAR(256)) USING ('000000XXXX0000'::TEXT);
```

### 匿名化（Anonymization）の手法

> 参照ページ: p.473

| 手法 | 内容 |
|---|---|
| **Replace with random** | ランダムな値に置き換える |
| **Shuffle** | シャッフルする |
| **Encrypt** | 暗号化する（**決定的**（deterministic）または**確率的**（probabilistic）） |
| **Hashing** | ハッシュ化する |

- 単純に**削除する**、または**最初から取り込まない**という選択肢もある

## ソルト（Key Salting）

> 参照ページ: p.474–475

### ソルトの仕組みと効果

> 参照ページ: p.474

```mermaid
flowchart TB
    D["データ<br/>（多くの場合はパスワード）"] --> A["データの前または後ろに<br/>salt を付加"]
    S["salt<br/>（ランダムな値）"] --> A
    A --> H["ハッシュ化"]
    H --> ST["保存"]
    class D,S io
    classDef io fill:#4a86c8,stroke:#1f4e79,color:#fff
```

※ スライドの文章から作成した図（スライドに図はありません）

| 効果 | 内容 |
|---|---|
| **rainbow table 攻撃を防ぐ** | よく使われるパスワードの**ハッシュを事前に計算**しておき、一致するものを探す攻撃を防ぐ |
| **同じデータでもハッシュが異なる** | salt が一意なので、同じデータ（同じパスワード 2 つなど）でも、**使われる箇所（instances）が異なれば同じハッシュにならない** |

| salt の使い方 | 内容 |
|---|---|
| **salt の値** | **強力で、暗号論的に安全なランダム値**を使う |
| **ローテーション** | salt を**定期的に**ローテーションする |
| **一意性** | **ユーザーごとに一意の salt** を持たせるべき |
| **保存前の処理** | パスワードは**保存する前に** salt を付けてハッシュ化する |

### ソルトの例

> 参照ページ: p.475

- 2 人のパスワードはどちらも `password123` だが、salt が異なるためハッシュ値も異なる

| Username | Salt value | String to be hashed | Hashed value = SHA256 (Password + Salt value) |
|---|---|---|---|
| user1 | `D;%yL9TS:5PalS/d` | `password123D;%yL9TS:5PalS/d` | `9C9B913EB1B6254F4737CE947EFD16F16E916F9D6EE5C1102A2002E48D4C88BD` |
| user2 | `)<,-<U(jLezy4j>*` | `password123)<,-<U(jLezy4j>*` | `6058B4EB46BD6487298B59440EC8E70EAE482239FF2B4E7CA69950DFBD5532F2` |
