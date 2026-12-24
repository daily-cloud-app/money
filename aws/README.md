# Daily Money Flow — AWS Backend

- [English](#english)
- [日本語](#日本語)

---

## English

An optional cloud backend for Daily Money Flow. It turns data you hand over (screenshots, receipts, PDF statements, payment notifications, forwarded mail) into transactions with generative AI, in **your own AWS account**. The developer does not run any server and no data passes through the developer.

> Requires an AWS account ([create free](https://aws.amazon.com/free/))

> [!NOTE]
> Deploy in **Tokyo (`ap-northeast-1`) or Osaka (`ap-northeast-3`)**. The default AI model is the `jp.` inference profile of Claude Sonnet 4.6 on Amazon Bedrock, which keeps processing inside Japan. Make sure the model can be used in your account (Bedrock console → Model access).

### Quick Start

[![Open in CloudShell](https://img.shields.io/badge/AWS-CloudShell-orange?logo=amazonaws)](https://console.aws.amazon.com/cloudshell/home?region=ap-northeast-3)

1. Click the **CloudShell** button above (it opens in Osaka)
2. Run the following commands:
   ```bash
   curl -sO https://raw.githubusercontent.com/daily-cloud-app/money/main/aws/template.yaml
   aws cloudformation deploy --stack-name daily-money-flow \
     --template-file template.yaml \
     --capabilities CAPABILITY_IAM
   ```
3. After completion, get the endpoint URL:
   ```bash
   aws cloudformation describe-stacks --stack-name daily-money-flow \
     --query "Stacks[0].Outputs[?OutputKey=='ApiEndpoint'].OutputValue" --output text
   ```
4. Copy the API endpoint URL from the output into the app

### Parameters

[![Launch Stack](https://s3.amazonaws.com/cloudformation-examples/cloudformation-launch-stack.png)](https://console.aws.amazon.com/cloudformation/home#/stacks/create)

You can also deploy via the Console GUI — upload `template.yaml` and fill in parameters through the form.

| Parameter | Default | Description |
|-----------|---------|-------------|
| AppName | `dmf` | Prefix for all resource names. Only one stack per name in a region |
| ModelId | `jp.anthropic.claude-sonnet-4-6` | Bedrock model or inference profile used for extraction. `jp.anthropic.claude-haiku-4-5-20251001-v1:0` is cheaper (about one third) but misread amounts and dates on real receipts in our tests |
| MonthlyJobLimit | `0` | Maximum AI jobs per user per month (0 = unlimited) |
| MailSubdomain | (empty) | Optional. A (sub)domain you own, for receiving forwarded mail. Empty = no mail receiving |
| SourceBaseUrl | this repository's `aws/lambda` | Where the deploy step fetches the Lambda code from |
| CodeS3Bucket / CodeS3Key | (empty) | Development only. Use a ZIP you uploaded yourself |

### Mail receiving (optional)

Without `MailSubdomain`, nothing mail-related is created. Screenshots, receipts, PDFs and notifications all work without it.

To forward mail (for example a card company's usage notification) into the app:

1. Pick a name under a domain you manage, for example `mail.example.com`, and set it as `MailSubdomain`.
2. The stack creates a Route 53 hosted zone for that name, the MX record, SES domain verification (DKIM) and the receiving rule.
3. **Delegate the name yourself.** Take the `MailNameServers` stack output and add an NS record for `MailSubdomain` with those values at the DNS service of the parent domain (for example `example.com`). Mail is received after the delegation has propagated.
4. In the app (the mail screen is planned and not in the app yet; until then call `GET /mail/status` from [API.md](../API.md)), get your own forwarding address (`in-…@<MailSubdomain>`) and set it as a forwarding target in your mail service. Gmail sends a confirmation code, which the app shows.

> [!NOTE]
> A region can have only one active SES receiving rule set. If you already receive mail with SES in the same region, deploy to another region.

### Connecting the App

1. **Settings** → Enter the endpoint URL → **Save**
2. **Account** icon (top right) → create an account (a confirmation code is sent by email) → sign in

### Deleting Resources

> [!WARNING]
> **Running the command below permanently deletes the data stored in the cloud (uploaded originals and extracted transactions).**
> This cannot be undone. **Back up anything you need first.**

The stack empties its own buckets on deletion, so one command removes everything:

```bash
aws cloudformation delete-stack --stack-name daily-money-flow
```

If you delegated `MailSubdomain`, also remove the NS record you added at the parent domain.

### Architecture

```
App → API Gateway (HTTP API, Cognito JWT) → Lambda (api) ── DynamoDB
        │                                        └─ S3 presigned URL
        └─ upload → S3 (users/…) ─┐
                                  ├→ SQS → Lambda (worker) → Bedrock (Claude Sonnet) → DynamoDB
Forwarded mail → SES → S3 (mail/…) → Lambda (mail) ─┘
```

- The app talks only to the API (`/info`, `/auth/*`, `/sync`, …), never to Cognito directly. See [API.md](../API.md)
- Each user's data is separated by the Cognito `sub` (`USER#<sub>`, `users/<sub>/`)
- Files go straight to S3 with presigned URLs. Originals are deleted after 30 days
- Failed jobs are retried three times, then moved to a dead-letter queue
- The Lambda code is fetched at deploy time from `SourceBaseUrl` and zipped into a bucket inside the stack, which is emptied on deletion

### Cost Estimate

All services are pay-per-use. The main cost is AI (Bedrock) usage per processed input. API Gateway, Lambda, DynamoDB, SQS and Cognito typically stay within the free tier for personal use. As a rough guide, expect about 100–250 JPY per user per month at normal use with Haiku; the default Sonnet costs about three times as much per input. These are estimates only; set `MonthlyJobLimit` to cap usage, and monitor your billing dashboard.

### Notes and Limitations

- The data is stored in your AWS account, and the account owner can read it (`adminCanReadData: true`)
- AI results can be wrong. Items with low confidence, an unknown mail sender, or a possible duplicate go to **review** instead of being booked
- Extracted transactions are put into a placeholder account (`クラウド取り込み`, balance 0)
- Not tested on a wide range of real bank apps and card mails yet

### Security Recommendations for Production

These are examples only — not an exhaustive list. Evaluate your own requirements and apply additional measures as needed.

- **WAF**: Place WAF in front of API Gateway
- **CORS restriction**: Limit `AllowOrigins` to specific domains
- **Access logging**: Enable API Gateway access logs via CloudWatch
- **Encryption**: Switch the raw bucket from SSE-S3 to SSE-KMS
- **Alarms**: Add CloudWatch alarms for Lambda errors, the dead-letter queue and Bedrock usage
- **IAM least privilege**: Remove unnecessary actions

---

## 日本語

Daily Money Flow 用の任意のクラウドバックエンドです。ご自身が渡したデータ（スクリーンショット、レシート、PDF の明細、支払い通知、転送メール）を、**ご自身の AWS アカウント内**で生成 AI により取引データに整理します。開発者はサーバーを運用せず、データが開発者を通ることもありません。

> AWS アカウントが必要です（[無料で作成](https://aws.amazon.com/free/)）

> [!NOTE]
> **東京（`ap-northeast-1`）または大阪（`ap-northeast-3`）** にデプロイしてください。既定の AI モデルは Amazon Bedrock の Claude Sonnet 4.6 の `jp.` 推論プロファイルで、処理が日本国内に収まります。お使いのアカウントでモデルが利用できることを確認してください（Bedrock コンソール → モデルアクセス）。

### クイックスタート

[![Open in CloudShell](https://img.shields.io/badge/AWS-CloudShell-orange?logo=amazonaws)](https://console.aws.amazon.com/cloudshell/home?region=ap-northeast-3)

1. 上記の **CloudShell** ボタンをクリック（大阪で開きます）
2. 以下を実行:
   ```bash
   curl -sO https://raw.githubusercontent.com/daily-cloud-app/money/main/aws/template.yaml
   aws cloudformation deploy --stack-name daily-money-flow \
     --template-file template.yaml \
     --capabilities CAPABILITY_IAM
   ```
3. 完了後、エンドポイントを確認:
   ```bash
   aws cloudformation describe-stacks --stack-name daily-money-flow \
     --query "Stacks[0].Outputs[?OutputKey=='ApiEndpoint'].OutputValue" --output text
   ```
4. 出力された API エンドポイント URL をアプリに入力

### パラメータ一覧

[![Launch Stack](https://s3.amazonaws.com/cloudformation-examples/cloudformation-launch-stack.png)](https://console.aws.amazon.com/cloudformation/home#/stacks/create)

GUI でデプロイする場合は、コンソールから `template.yaml` をアップロードし、フォームでパラメータを入力できます。

| パラメータ | デフォルト | 説明 |
|-----------|-----------|------|
| AppName | `dmf` | リソース名のプレフィックス。同じリージョンでは名前ごとに 1 スタックのみ |
| ModelId | `jp.anthropic.claude-sonnet-4-6` | 抽出に使う Bedrock のモデルまたは推論プロファイル。`jp.anthropic.claude-haiku-4-5-20251001-v1:0` は費用が約3分の1ですが、実際のレシートで金額や日付を読み誤ることがありました |
| MonthlyJobLimit | `0` | 1 人あたり月の AI 処理件数の上限（0 = 無制限） |
| MailSubdomain | （空） | 任意。メール受信に使う、ご自身が管理するドメイン（サブドメイン）。空ならメール受信なし |
| SourceBaseUrl | このリポジトリの `aws/lambda` | デプロイ時に Lambda コードを取得する場所 |
| CodeS3Bucket / CodeS3Key | （空） | 開発用。自分でアップロードした ZIP を使う場合 |

### メール受信（任意）

`MailSubdomain` を指定しなければ、メール関連のリソースは何も作られません。スクリーンショット・レシート・PDF・通知は、メール受信なしで使えます。

カード会社の利用通知などのメールをアプリに転送するには:

1. ご自身が管理するドメイン配下の名前（例: `mail.example.com`）を決め、`MailSubdomain` に指定します。
2. スタックが、その名前の Route 53 ホストゾーン、MX レコード、SES のドメイン検証（DKIM）、受信ルールを作成します。
3. **委任はご自身で行います。** スタックの出力 `MailNameServers` の値を使い、親ドメイン（例: `example.com`）の DNS サービスに、`MailSubdomain` の NS レコードを追加してください。委任が反映されるとメールを受信できます。
4. アプリ（メール画面は今後追加予定で、現時点では [API.md](../API.md) の `GET /mail/status` を直接呼びます）で自分専用の転送先アドレス（`in-…@<MailSubdomain>`）を確認し、お使いのメールサービスの転送先に設定します。Gmail は確認コードを送ってくるので、アプリに表示されます。

> [!NOTE]
> SES の受信ルールセットは、1 リージョンに 1 つしか有効にできません。同じリージョンで既に SES でメールを受信している場合は、別のリージョンにデプロイしてください。

### アプリでの接続

1. **設定** → エンドポイント URL を入力 → **保存**
2. 右上の**アカウント**アイコン → アカウント作成（確認コードがメールで届きます）→ ログイン

### リソースの削除

> [!WARNING]
> **以下のコマンドを実行すると、クラウド上に保存されたデータ（アップロードした原本と、読み取った取引）もすべて削除されます。**
> 元に戻すことはできません。**必要なデータは事前にバックアップしてください。**

スタックは削除時に自分のバケットを空にするため、次の 1 コマンドですべて削除されます。

```bash
aws cloudformation delete-stack --stack-name daily-money-flow
```

`MailSubdomain` を委任した場合は、親ドメインに追加した NS レコードも削除してください。

### アーキテクチャ

```
アプリ → API Gateway (HTTP API, Cognito JWT) → Lambda (api) ── DynamoDB
          │                                        └─ S3 署名付き URL
          └─ アップロード → S3 (users/…) ─┐
                                          ├→ SQS → Lambda (worker) → Bedrock (Claude Sonnet) → DynamoDB
転送メール → SES → S3 (mail/…) → Lambda (mail) ─┘
```

- アプリは API（`/info`、`/auth/*`、`/sync` など）とだけ通信し、Cognito とは直接通信しません。詳しくは [API.md](../API.md)
- ユーザーごとのデータは Cognito の `sub` で分離されます（`USER#<sub>`、`users/<sub>/`）
- ファイルは署名付き URL で直接 S3 に送られます。原本は 30 日後に自動削除されます
- 失敗した処理は 3 回再試行し、その後はデッドレターキューに移ります
- Lambda コードはデプロイ時に `SourceBaseUrl` から取得し、スタック内のバケットに ZIP 化されます（削除時に空になります）

### 費用の目安

すべて従量課金です。主な費用は、1 件処理するごとの AI（Bedrock）の利用料です。API Gateway、Lambda、DynamoDB、SQS、Cognito は、個人利用なら通常は無料枠に収まります。目安として、Haiku なら通常の利用で 1 人あたり月 100〜250 円程度です。既定の Sonnet は 1 件あたりの単価が約3倍です。あくまで目安であり、`MonthlyJobLimit` で上限を設け、請求の監視を行ってください。

### 注意と制限

- データはご自身の AWS アカウントに保存され、アカウントの所有者は読み取れます（`adminCanReadData: true`）
- AI の結果は誤ることがあります。確からしさが低いもの、未登録の差出人のメール、重複の可能性があるものは、登録せず**確認待ち**になります
- 読み取った取引は、仮の口座（`クラウド取り込み`、残高 0）に入ります
- 実際の銀行アプリやカードメールでの幅広い検証は、まだ行っていません

### 本番運用に向けたセキュリティ推奨事項

あくまで例であり、網羅的なリストではありません。ご自身の要件を評価し、必要に応じて追加の対策を行ってください。

- **WAF**: API Gateway の前段に WAF を配置
- **CORS 制限**: `AllowOrigins` を特定のドメインに限定
- **アクセスログ**: CloudWatch で API Gateway のアクセスログを有効化
- **暗号化**: 原本バケットを SSE-S3 から SSE-KMS に変更
- **アラーム**: Lambda のエラー、デッドレターキュー、Bedrock の利用量に CloudWatch アラームを設定
- **IAM 最小権限**: 不要なアクションを削除
