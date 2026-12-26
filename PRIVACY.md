# Privacy Policy — Daily Money Flow

- [English](#english)
- [日本語](#日本語)

---

## English

Last updated: December 26, 2026

### 1. Introduction

Daily Money Flow ("the App") is a personal finance application for managing assets, a household ledger, scheduled payments and refunds, and balances.

The data you enter is stored on your device. The App uses no advertising SDKs, no analytics SDKs, and no crash reporting SDKs. The developer does not operate any server for the App and does not collect your data.

By default (the built-in **Guest** account) the App works entirely on your device and communicates with no one. Optionally, you can register the URL of a cloud endpoint that **you or your administrator prepared**, create an account on it, and sync. Nothing is sent anywhere until you register such a URL.

### 2. Information We Collect

The developer does not collect any information. The App handles the following information.

#### Information Stored on Device

| Data | Purpose |
|------|---------|
| Accounts (name, type, balance, balance date/time) and holdings | Asset overview |
| Transactions (date, description, amount, category, payment method, source) | Household ledger |
| Scheduled payments and refunds (counterparty, amount, due date, account, memo) | Scheduling, notifications, balance forecast |
| Recurring income/expense rules and recurring transfers | Recurring items |
| Transfers, deposits and bank transfers between accounts | Account balances |
| Receipts you enter (merchant, date, total, line items, and a reference to the image file if you attached one) | Linking receipts to ledger entries |
| Imported CSV rows | Ledger entries (the CSV file itself is not kept by the App) |
| App settings (endpoint URL, display name and color of each account, sync state and last sync time) | App configuration |
| Sign-in tokens, if you sign in to an endpoint | Authenticating to that endpoint |

All data is stored in a SQLite database in the app's private storage area on the device. The Guest account and each signed-in account have separate databases. Sign-in tokens are stored in the Android secure storage (Keystore-backed). Uninstalling the App removes this data from your device. Depending on your device settings, the Android system backup may include app data in your own Google account backup; this is controlled by the operating system and your Google account, not by the developer.

#### Information Sent to Your Cloud Endpoint (Optional)

This happens **only if you register an endpoint URL** (Settings) and sign in. The endpoint is prepared and managed by you or your administrator. The developer does not receive this data.

| Data | When | Destination |
|------|------|-------------|
| User name, password, and (only if the endpoint asks for them) email address or phone number; confirmation codes | Sign-up, sign-in, password reset | The endpoint you registered (for example, an endpoint that uses Amazon Cognito) |
| Access token / refresh token | Every request after sign-in | Only the endpoint it was issued by |
| Sync cursor (position of the last data received) | Sync | The endpoint you registered |

The App's sync downloads transactions and balances prepared by the endpoint into your device. In the current version, the App does **not** upload the accounts, transactions, schedules or other data stored on your device to the endpoint.

**The administrator of the endpoint can view the data stored on that endpoint.** The App shows a notice about this when the endpoint says so. Register only endpoints you trust.

### 3. Features Not Yet Available

- **AI reading of receipts, screenshots, notifications and forwarded email.** The cloud side is designed to organize such inputs with generative AI, but the App does not yet send receipt images, screenshots, notifications or email to any endpoint. The receipt screen currently supports manual entry only. The App does not read your notifications or email.
- **Ask AI.** The code exists, but there is currently no screen or setting that lets you use it, so no questions or financial summaries are sent.

If these features are added to the App, this policy will be updated before they are released.

### 4. Information We Do Not Collect

- Location (GPS)
- Contacts
- Microphone
- Advertising ID
- Analytics data
- Crash reports
- Hardware identifiers such as IMEI or MAC address
- Cookies
- Bank or card login credentials (the App never asks for them)

No analytics SDK (Firebase Analytics, Google Analytics, etc.), advertising SDK, or crash reporting SDK is included.

### 5. Payment Reminders (Notifications)

The App uses on-device local notifications to remind you of payment and refund due dates (the day before and on the due day, at 9:00 Japan time). Notification content is never sent to any external server. On Android 13 and later, notification permission is required to show notifications; all other features remain available if you decline it.

### 6. Sync (Optional)

After you register an endpoint URL and sign in, the App requests updates from that endpoint when you sign in and when you tap the sync action in the App, and stores the response on your device. A background sync job is included in the App, but it has no setting to turn it on in the current version. Each signed-in account keeps its own sync position, and data from one account is not mixed into another.

### 7. Permissions

| Permission | Purpose |
|------------|---------|
| `INTERNET` | Communication with the endpoint you registered (only when you use one) |
| `POST_NOTIFICATIONS` (Android 13+) | Show payment reminder notifications |
| `RECEIVE_BOOT_COMPLETED` | Restore scheduled reminders and background jobs after the device restarts |

The App does not request access to location, contacts, or microphone. Images and CSV files are selected by you through the Android system picker or camera app. The App accepts only HTTPS endpoint URLs in release builds.

### 8. Third-Party Sharing

The App does not provide, sell, or share user data with third parties for advertising or marketing. The App has no developer-operated backend. The App itself does not send data to anyone other than the endpoint you register. What an endpoint does with data it holds is determined by its operator, so please review the policy of any endpoint you use.

### 9. Data Deletion

- **Delete all data**: Use "Delete all data" in Settings to remove accounts, transactions, schedules, rules, receipts and sync state of the currently selected account from the device.
- **Uninstall**: Uninstalling the App removes all on-device data.
- **Sign-in tokens and cloud accounts**: Logging out, or resetting the endpoint in Settings, removes the sign-in tokens. Resetting the endpoint also removes the signed-in accounts and their data from the device. Guest data stays.
- **Data held by your endpoint**: Deleting data on the endpoint (including your cloud account) is up to the operator of that endpoint.

### 10. Security

- Release builds communicate only over HTTPS (TLS)
- Sign-in tokens are stored in secure storage and sent only to the endpoint that issued them
- Local data is stored in the app's private storage area on the device

### 11. Children

The App is not intended for users under 18 years of age.

### 12. Disclaimer

Balance forecasts are estimates based on the data you enter or sync. They may differ from your actual balances (for example, business days are calculated as Monday to Friday and Japanese public holidays are not considered). The App may be modified or discontinued without notice. The developer is not liable for damages arising from use of the App, including data loss, sync failures, or decisions made based on forecasts.

### 13. Changes to This Policy

This policy may be updated as needed. Significant changes will be communicated through app updates.

### 14. Contact

- GitHub: https://github.com/daily-cloud-app/money/issues

---

## 日本語

最終更新日: 2026年12月26日

### 1. はじめに

Daily Money Flow（以下「本アプリ」）は、資産・家計簿・支払いや返金の予定・残高を管理するための家計管理アプリケーションです。

入力したデータは端末内に保存されます。本アプリは広告 SDK、アナリティクス SDK、クラッシュレポート SDK を一切使用しません。開発者は本アプリのためのサーバーを運用しておらず、利用者のデータを収集しません。

初期状態（内蔵の**ゲスト**アカウント）では、本アプリは端末内だけで動作し、どこにも通信しません。任意で、**利用者ご自身（または管理者）が用意したクラウドのエンドポイント**の URL を登録し、そのエンドポイントにアカウントを作成して同期できます。URL を登録するまで、何も送信されません。

### 2. 収集する情報

開発者は、いかなる情報も収集しません。本アプリは次の情報を取り扱います。

#### 端末内に保存する情報

| データ | 目的 |
|--------|------|
| 口座（名称、種別、残高、残高の基準日時）と保有銘柄 | 資産の表示 |
| 取引（日付、内容、金額、カテゴリ、支払い方法、取込元） | 家計簿 |
| 支払い・返金の予定（相手先、金額、期限、対象口座、メモ） | 予定の管理、通知、残高の予測 |
| 定期的な収入・支出のルール、定期振替 | 繰り返しの項目 |
| 口座間の振替・振込・入金 | 口座残高 |
| 利用者が入力したレシート（店名、日付、合計、商品の内訳、画像を添付した場合は画像ファイルへの参照） | レシートと家計簿の紐づけ |
| 取り込んだ CSV の行 | 家計簿への登録（CSV ファイル自体は本アプリでは保持しません） |
| アプリの設定（エンドポイントの URL、アカウントごとの表示名と色、同期の状態と前回の同期時刻） | アプリの設定 |
| ログイン用トークン（エンドポイントにログインした場合） | そのエンドポイントへの認証 |

データはすべて、端末内のアプリ専用領域にある SQLite データベースに保存されます。ゲストとログイン済みの各アカウントは、別々のデータベースを使います。ログイン用トークンは、Android のセキュアストレージ（Keystore）に保存されます。アンインストールすると、これらのデータは端末から削除されます。端末の設定によっては、Android のシステムバックアップが、利用者自身の Google アカウントのバックアップにアプリのデータを含める場合があります。これは OS と利用者の Google アカウントが管理するもので、開発者は関与しません。

#### クラウドのエンドポイントへ送信する情報（任意）

これは、設定で**エンドポイントの URL を登録**してログインした場合にのみ行われます。エンドポイントは、利用者または管理者が用意・管理するものです。開発者はこのデータを受け取りません。

| データ | 送信するとき | 送信先 |
|--------|--------------|--------|
| ユーザー名、パスワード、（エンドポイントが求める場合のみ）メールアドレスまたは電話番号、確認コード | 新規登録、ログイン、パスワード再設定 | 登録したエンドポイント（たとえば Amazon Cognito を使うエンドポイント） |
| アクセストークン・リフレッシュトークン | ログイン後の各リクエスト | 発行したエンドポイントのみ |
| 同期カーソル（最後に受け取ったデータの位置） | 同期 | 登録したエンドポイント |

同期では、エンドポイントが用意した取引や残高を端末へ取り込みます。現在のバージョンの本アプリは、端末内の口座・取引・予定などのデータをエンドポイントへ**アップロードしません**。

**エンドポイントの管理者は、そのエンドポイントに保存されたデータを閲覧できます。** エンドポイントがそのように通知した場合、本アプリはその旨を画面に表示します。信頼できるエンドポイントだけを登録してください。

### 3. まだ利用できない機能

- **レシート・スクリーンショット・通知・転送メールの AI 読み取り。** クラウド側は、これらの入力を生成 AI で整理する設計ですが、本アプリはまだ、レシート画像・スクリーンショット・通知・メールをどのエンドポイントにも送信しません。レシート画面は、現在は手入力のみです。本アプリが通知やメールを読み取ることはありません。
- **AIに聞く。** コードは含まれていますが、現在は利用できる画面や設定がないため、質問や資産の集計が送信されることはありません。

これらの機能を本アプリに追加する場合は、公開前に本ポリシーを更新します。

### 4. 収集しない情報

- 位置情報（GPS）
- 連絡先
- マイク
- 広告 ID
- アナリティクスデータ
- クラッシュレポート
- IMEI や MAC アドレスなどのハードウェア識別子
- Cookie
- 銀行やカードのログイン情報（本アプリは入力を求めません）

アナリティクス SDK（Firebase Analytics、Google Analytics など）、広告 SDK、クラッシュレポート SDK は含まれていません。

### 5. 支払いの通知（リマインダー）

本アプリは、支払い・返金の期限（期限の前日と当日の日本時間 9:00）をお知らせするために、端末内のローカル通知を使用します。通知の内容が外部のサーバーに送信されることはありません。Android 13 以降では通知の許可が必要です。許可しない場合でも、他の機能はすべて利用できます。

### 6. 同期（任意）

エンドポイントの URL を登録してログインすると、本アプリは、ログインしたときと、アプリ内の同期操作をしたときに、そのエンドポイントへ更新を要求し、応答を端末内に保存します。本アプリにはバックグラウンド同期の仕組みも含まれていますが、現在のバージョンでは、これをオンにする設定項目はありません。ログイン済みのアカウントごとに同期の位置を別々に持ち、あるアカウントのデータが別のアカウントに混ざることはありません。

### 7. 権限

| 権限 | 目的 |
|------|------|
| `INTERNET` | 登録したエンドポイントとの通信（利用する場合のみ） |
| `POST_NOTIFICATIONS`（Android 13 以降） | 支払いの通知の表示 |
| `RECEIVE_BOOT_COMPLETED` | 端末の再起動後に、予約済みの通知とバックグラウンド処理を復元 |

本アプリは、位置情報、連絡先、マイクへのアクセスを要求しません。画像や CSV ファイルは、利用者が Android の標準のピッカーやカメラアプリを通じて選択します。リリース版は HTTPS のエンドポイント URL のみを受け付けます。

### 8. 第三者への提供

本アプリは、広告やマーケティングのために利用者のデータを第三者に提供・販売・共有しません。本アプリには、開発者が運用するバックエンドはありません。本アプリ自体が、登録したエンドポイント以外にデータを送信することはありません。エンドポイントが保存したデータをどう扱うかは、その運営者が決めますので、利用するエンドポイントのポリシーをご確認ください。

### 9. データの削除

- **すべてのデータの削除**: 設定の「すべてのデータを削除」で、選択中のアカウントの口座・取引・予定・ルール・レシート・同期状態を端末から削除できます。
- **アンインストール**: アンインストールすると、端末内のデータがすべて削除されます。
- **ログイン用トークンとクラウドのアカウント**: ログアウトするか、設定でエンドポイントをリセットすると、ログイン用トークンが削除されます。エンドポイントをリセットすると、ログイン済みのアカウントとそのデータも端末から削除されます。ゲストのデータは残ります。
- **エンドポイントに保存されたデータ**: エンドポイント上のデータ（クラウドのアカウントを含む）の削除は、そのエンドポイントの運営者が行います。

### 10. セキュリティ

- リリース版は HTTPS（TLS）のみで通信します
- ログイン用トークンはセキュアストレージに保存し、発行したエンドポイントにのみ送信します
- 端末内のデータは、アプリの専用領域に保存されます

### 11. 子どもについて

本アプリは、18歳未満の方の利用を想定していません。

### 12. 免責事項

残高予測は、利用者が入力・同期したデータに基づく見込みであり、実際の残高と異なる場合があります（たとえば、営業日は月〜金で計算し、日本の祝日は考慮していません）。本アプリは、予告なく変更または提供を終了することがあります。データの損失、同期の失敗、予測に基づく判断などによって生じた損害について、開発者は責任を負いません。

### 13. 本ポリシーの変更

本ポリシーは、必要に応じて更新されることがあります。重要な変更は、アプリのアップデートを通じてお知らせします。

### 14. お問い合わせ

- GitHub: https://github.com/daily-cloud-app/money/issues
