# Daily Money Flow — Infrastructure Samples

- [English](#english)
- [日本語](#日本語)

---

## English

Sample backend implementations for the Daily Money Flow app.
They are optional: the app works on its own, and they only add cloud features (account sign-in, sync, AI reading of screenshots, receipts, statements, notifications and forwarded mail).
These are reference implementations to help you get started — feel free to modify or use them as a base for your own setup.

You run them in **your own cloud account**. The developer operates no server and no data passes through the developer.

> [!NOTE]
> These are reference samples, not production-ready code. They work but are kept simple. Review, harden, and adapt them to your own security, compliance, scaling, and cost requirements before real use. Provided "as is" without warranty; use at your own risk. Cloud usage may incur charges — monitor billing and clean up unused resources.

### Providers

You are not limited to these providers — any server that implements the [API specification](API.md) will work with the app.

- [**AWS**](aws/README.md)
- **GCP** — Coming soon
- **Azure** — Coming soon

### Service Comparison

| Component | AWS |
|-----------|-----|
| API | API Gateway |
| Logic | Lambda |
| Database | DynamoDB |
| File Storage | S3 |
| Auth | Cognito |
| AI | Amazon Bedrock (Claude Sonnet) |
| Mail receiving (optional) | SES |
| IaC | CloudFormation |

---

## 日本語

Daily Money Flow アプリ用のバックエンド実装サンプルです。
これらは任意です。アプリ単体でも動作し、クラウド機能（アカウントのログイン、同期、スクリーンショット・レシート・明細・通知・転送メールの AI 読み取り）を追加するためだけのものです。
これらはリファレンス実装であり、自由に変更して利用できます。

**ご自身のクラウドアカウント**で動かします。開発者はサーバーを運用せず、データが開発者を通ることもありません。

> [!NOTE]
> これらはリファレンス用のサンプルであり、本番運用向けのコードではありません。動作はしますがシンプルな構成です。実利用の前に、セキュリティ・コンプライアンス・スケーリング・コストなどをご自身の要件に合わせて確認・強化・調整してください。現状のまま（"as is"）無保証で提供され、利用は自己責任です。クラウド利用で課金が発生する場合があるため、請求の監視と不要リソースの削除をお願いします。

### プロバイダー

[API 仕様](API.md) に準拠するサーバーであれば、これらのプロバイダーに限りません。

- [**AWS**](aws/README.md)
- **GCP** — Coming soon
- **Azure** — Coming soon

### サービス比較

| コンポーネント | AWS |
|---------------|-----|
| API | API Gateway |
| ロジック | Lambda |
| データベース | DynamoDB |
| ファイルストレージ | S3 |
| 認証 | Cognito |
| AI | Amazon Bedrock (Claude Sonnet) |
| メール受信（任意） | SES |
| IaC | CloudFormation |
