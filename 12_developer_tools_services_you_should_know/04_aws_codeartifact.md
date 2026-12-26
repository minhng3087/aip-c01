# AWS CodeArtifact

> 参照ページ: p.589–592

## CodeArtifact とは

> 参照ページ: p.589–590

| 観点 | 内容 |
|---|---|
| **コードの依存関係（code dependencies）** | ソフトウェアパッケージはビルドのために互いに依存し、新しいパッケージも作られていく |
| **アーティファクト管理（artifact management）** | 依存関係を**保存・取得**すること |
| **従来の方法** | 自前のアーティファクト管理システムを構築する必要がある |
| **CodeArtifact** | ソフトウェア開発向けの、**安全でスケーラブル、かつコスト効率の高い**アーティファクト管理 |
| **対応する依存関係管理ツール** | **Maven、Gradle、npm、yarn、twine、pip、NuGet** などの一般的なツール |
| **依存関係の取得** | 開発者と **CodeBuild** は、CodeArtifact から**直接**依存関係を取得できる |

![AWS CodeArtifact の構成（スライド p.590）](images/04_p590_codeartifact_overview.png)

## EventBridge との統合

> 参照ページ: p.591

![CodeArtifact と EventBridge の統合（スライド p.591）](images/04_p591_codeartifact_eventbridge.png)

- パッケージのバージョンが**作成・変更・削除**されると、イベントが作成される
- EventBridge から **CodePipeline** を開始し、**最新のセキュリティ修正**を取り込んでアプリケーションを再ビルド・再デプロイできる

## Resource Policy

> 参照ページ: p.592

- **別のアカウント**に CodeArtifact へのアクセスを許可するために使える
- 1 つのプリンシパル（principal）は、リポジトリ内の**すべてのパッケージを読み取れるか、まったく読み取れないか**のどちらか

![別アカウントからのパッケージの読み取り（スライド p.592）](images/04_p592_codeartifact_cross_account.png)

![Repository Resource Policy の例（スライド p.592）](images/04_p592_repository_resource_policy.png)
