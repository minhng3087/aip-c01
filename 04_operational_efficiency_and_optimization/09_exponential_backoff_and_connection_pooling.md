# Exponential Backoff と Connection Pooling

> 参照ページ: p.302–303

## Exponential Backoff

> 参照ページ: p.302

- **失敗した API 呼び出しを制御された方法で再試行**する手法
  - 障害中のサービスに**リクエストを殺到させない**
- **AWS SDK クライアント**のカスタムリトライポリシー（SkillBuilder の妙に具体的なガイダンス）：

| 設定 | 値 |
|---|---|
| 開始待機時間 | **100ms** |
| バックオフ係数（Backoff factor） | **2** |
| 最大リトライ回数 | **3〜5 回** |
| ジッター（Jitter） | **±100ms**（クライアント間で**リトライが同期するのを防ぐ**） |

## Connection Pooling

> 参照ページ: p.303

```mermaid
flowchart LR
    C["HTTP client application"] --> P["HTTP Connection Pool"]
    C --> P
    C --> P
```

- **HTTP クライアント**向け
- リクエストごとに新しい接続を確立するのではなく、**開いた接続のプール**を維持して常に使い回す
- SkillBuilder の妙に具体的なガイダンス：

| 設定 | 値 |
|---|---|
| 接続数 | **インスタンスあたり 10〜20 接続** |
| 接続の TTL | **60〜300 秒** |

- **リソース使用率**と**接続再利用の効率**のバランスをとる
