# Privacy Policy — Daily Money Flow

- [English](#english)
- [日本語](#日本語)

---

## English

Last updated: December 16, 2026

### 1. Introduction

Daily Money Flow ("the App") is a personal finance application for managing assets, a household ledger, balance forecasts, and scheduled payments.

The data you enter is stored only on your device. The App uses no advertising SDKs, no analytics SDKs, and no crash reporting SDKs. The developer does not operate any server for the App and does not collect your data.

Some features (Sync, Receipt scanning, and Ask AI) are **optional and disabled until you configure them**. They communicate only with the endpoint (URL) that **you** enter in Settings. Nothing is sent until you set a URL.

### 2. Information We Collect

The developer does not collect any information. The App handles the following information on your device.

#### Information Stored on Device

| Data | Purpose |
|------|---------|
| Accounts (name, type, balance, balance date/time) | Asset overview and balance forecast |
| Transactions (date, description, amount, category, source) | Household ledger |
| Scheduled payments and refunds (counterparty, amount, due date, account, memo, optional document image) | Payment management, notifications, forecast |
| Recurring rules (frequency, amount, start/end date, holiday adjustment) | Recurring income and expenses |
| Receipts (merchant, date, total, line items, optional image) | Linking receipts to ledger entries |
| Imported CSV rows | Ledger entries (the CSV file itself is not kept by the App) |
| Settings (API URLs, sync on/off and interval, last sync time and result) | App configuration |
| Authentication tokens (optional) | Authenticating to the endpoints you configure |

All local data is stored in the app's private storage area on the device. Authentication tokens are stored in the platform secure storage. Uninstalling the App removes this data from your device. Depending on your device settings, the Android system backup may include app data in your own Google account backup; this is controlled by the operating system and your Google account, not by the developer.

#### Information Sent by Optional Features

These features send data **only to the URL you entered**. The endpoint is prepared and managed by you (or a party you choose). The developer does not receive this data.

| Data | Feature | Destination |
|------|---------|-------------|
| Authentication token (if you set one) | Sync / Receipt scanning / Ask AI | Only the endpoint it was set for |
| Receipt image (JPEG or PNG, up to 5 MiB) | Receipt scanning | The Receipt API URL you set |
| Your question and the summary data needed to answer it (for example account names, balances, forecasts, category totals, or payment lists for the scope you chose) | Ask AI | The Assistant API URL you set |
| Request for account/transaction updates (a cursor value) | Sync | The Sync API URL you set |

Answers from Ask AI never change data on your device.

### 3. Information We Do Not Collect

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

### 4. Payment Reminders (Notifications)

The App uses on-device local notifications to remind you of payment and refund due dates (the day before and on the due day, at 9:00 Japan time). Notification content is never sent to any external server. On Android 13 and later, notification permission is required to show notifications; all other features remain available if you decline it.

### 5. Sync (Optional)

When you set a Sync API URL and turn on automatic sync, the App periodically requests updates from that URL in the background (every 1 to 24 hours, only when a network is available) and stores the response on your device. You can turn this off at any time in Settings. Changing the Sync URL starts a new connection; data from a previous connection is not mixed into the new one.

### 6. Receipt Scanning and Ask AI (Optional)

- **Receipt scanning**: Only the image you choose is sent to the Receipt API URL you set. You can edit the result before saving. If no URL is set, the App guides you to Settings and you can still enter receipts manually.
- **Ask AI**: Only your question and the aggregated data needed to answer it are sent to the Assistant API URL you set. If no URL is set, the App guides you to Settings.

The App accepts only HTTPS URLs in release builds. What the endpoint does with the data you send (for example, forwarding it to an AI service) is determined by the endpoint operator, so please review the policy of any service you connect.

### 7. Permissions

| Permission | Purpose |
|------------|---------|
| `INTERNET` | Communication with the endpoints you configure |
| `POST_NOTIFICATIONS` (Android 13+) | Show payment reminder notifications |
| `RECEIVE_BOOT_COMPLETED` | Reschedule reminders and background sync after device restart |

The App does not request access to location, contacts, or microphone. Images and CSV files are selected by you through the Android system picker or camera app.

### 8. Third-Party Sharing

The App does not provide, sell, or share user data with third parties for advertising or marketing. The App has no developer-operated backend.

### 9. Data Deletion

- **Delete all data**: Use "Delete all data" in Settings to remove accounts, transactions, schedules, rules, receipts, and sync state from the device.
- **Uninstall**: Uninstalling the App removes all on-device data.
- **Authentication tokens**: Clear the token field in Settings to remove it from secure storage.
- **Data held by your endpoints**: Deleting data on the endpoints you configure is up to the operator of those endpoints.

### 10. Security

- Release builds communicate only over HTTPS (TLS)
- Authentication tokens are stored in secure storage and sent only to the endpoint they were set for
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

最終更新日: 2026年12月16日

### 1. はじめに

Daily Money Flow（以下「本アプリ」）は、資産・家計簿・残高予測・支払い予定を管理するための家計管理アプリケーションです。

入力したデータは端末内にのみ保存されます。本アプリは広告 SDK、アナリティクス SDK、クラッシュレポート SDK を一切使用しません。開発者は本アプリのためのサーバーを運用しておらず、利用者のデータを収集しません。

一部の機能（同期、レシート読み取り、AIに聞く）は**任意であり、設定するまで動作しません**。これらは、利用者が設定画面で入力した接続先（URL）とのみ通信します。URL を設定するまで、何も送信されません。

### 2. 収集する情報

開発者は、いかなる情報も収集しません。本アプリは、端末内で次の情報を取り扱います。

#### 端末内に保存する情報

| データ | 目的 |
|--------|------|
| 口座（名称、種別、残高、残高の基準日時） | 資産の表示と残高予測 |
| 取引（日付、内容、金額、カテゴリ、取込元） | 家計簿 |
| 支払い・返金の予定（相手先、金額、期限、対象口座、メモ、任意の書類画像） | 支払い管理、通知、残高予測 |
| 繰り返しルール（頻度、金額、開始日・終了日、休日の調整） | 定期的な収入と支出 |
| レシート（店名、日付、合計、商品の内訳、任意の画像） | レシートと家計簿の紐づけ |
| 取り込んだ CSV の行 | 家計簿への登録（CSV ファイル自体は本アプリでは保持しません） |
| 設定（API の URL、同期のオン/オフと間隔、前回の同期時刻と結果） | アプリの設定 |
| 認証トークン（任意） | 利用者が設定した接続先への認証 |

端末内のデータはすべて、アプリの専用領域に保存されます。認証トークンは、プラットフォームのセキュアストレージに保存されます。アンインストールすると、これらのデータは端末から削除されます。端末の設定によっては、Android のシステムバックアップが、利用者自身の Google アカウントのバックアップにアプリのデータを含める場合があります。これは OS と利用者の Google アカウントが管理するもので、開発者は関与しません。

#### 任意の機能で送信する情報

これらの機能は、**利用者が入力した URL にのみ**データを送信します。接続先は利用者（または利用者が選んだ相手）が用意・管理するものであり、開発者はこのデータを受け取りません。

| データ | 機能 | 送信先 |
|--------|------|--------|
| 認証トークン（設定した場合） | 同期 / レシート読み取り / AIに聞く | 設定した接続先のみ |
| レシート画像（JPEG または PNG、5 MiB 以下） | レシート読み取り | 設定したレシート解析 API の URL |
| 質問と、回答に必要な集計データ（選んだ対象に応じた口座名、残高、予測、カテゴリ別の集計、支払いの一覧など） | AIに聞く | 設定した AI 相談 API の URL |
| 口座・取引の更新の取得要求（カーソル値） | 同期 | 設定した同期 API の URL |

AIに聞く機能の回答が、端末内のデータを変更することはありません。

### 3. 収集しない情報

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

### 4. 支払いの通知（リマインダー）

本アプリは、支払い・返金の期限（期限の前日と当日の日本時間 9:00）をお知らせするために、端末内のローカル通知を使用します。通知の内容が外部のサーバーに送信されることはありません。Android 13 以降では通知の許可が必要です。許可しない場合でも、他の機能はすべて利用できます。

### 5. 同期（任意）

同期 API の URL を設定し、自動取得をオンにすると、本アプリは、ネットワークが使えるときに、1〜24時間ごとにバックグラウンドでその URL へ更新を要求し、応答を端末内に保存します。設定でいつでもオフにできます。同期 URL を変更すると新しい接続として扱われ、以前の接続のデータが新しい接続に混ざることはありません。

### 6. レシート読み取りとAIに聞く（任意）

- **レシート読み取り**: 利用者が選んだ画像のみを、設定したレシート解析 API の URL に送信します。保存前に結果を編集できます。URL が未設定の場合は設定画面へご案内します。手入力でもレシートを登録できます。
- **AIに聞く**: 質問と、回答に必要な集計データのみを、設定した AI 相談 API の URL に送信します。URL が未設定の場合は設定画面へご案内します。

リリース版は HTTPS の URL のみを受け付けます。送信したデータを接続先がどう扱うか（たとえば AI サービスへ転送するかどうか）は接続先の運営者が決めますので、接続するサービスのポリシーをご確認ください。

### 7. 権限

| 権限 | 目的 |
|------|------|
| `INTERNET` | 利用者が設定した接続先との通信 |
| `POST_NOTIFICATIONS`（Android 13 以降） | 支払いの通知の表示 |
| `RECEIVE_BOOT_COMPLETED` | 端末の再起動後に通知とバックグラウンド同期を再設定 |

本アプリは、位置情報、連絡先、マイクへのアクセスを要求しません。画像や CSV ファイルは、利用者が Android の標準のピッカーやカメラアプリを通じて選択します。

### 8. 第三者への提供

本アプリは、広告やマーケティングのために利用者のデータを第三者に提供・販売・共有しません。本アプリには、開発者が運用するバックエンドはありません。

### 9. データの削除

- **すべてのデータの削除**: 設定の「すべてのデータを削除」で、口座・取引・予定・ルール・レシート・同期状態を端末から削除できます。
- **アンインストール**: アンインストールすると、端末内のデータがすべて削除されます。
- **認証トークン**: 設定でトークンの欄を空にすると、セキュアストレージから削除されます。
- **接続先に保存されたデータ**: 利用者が設定した接続先に保存されたデータの削除は、その接続先の運営者が行います。

### 10. セキュリティ

- リリース版は HTTPS（TLS）のみで通信します
- 認証トークンはセキュアストレージに保存し、設定した接続先にのみ送信します
- 端末内のデータは、アプリの専用領域に保存されます

### 11. 子どもについて

本アプリは、18歳未満の方の利用を想定していません。

### 12. 免責事項

残高予測は、利用者が入力・同期したデータに基づく見込みであり、実際の残高と異なる場合があります（たとえば、営業日は月〜金で計算し、日本の祝日は考慮していません）。本アプリは、予告なく変更または提供を終了することがあります。データの損失、同期の失敗、予測に基づく判断などによって生じた損害について、開発者は責任を負いません。

### 13. 本ポリシーの変更

本ポリシーは、必要に応じて更新されることがあります。重要な変更は、アプリのアップデートを通じてお知らせします。

### 14. お問い合わせ

- GitHub: https://github.com/daily-cloud-app/money/issues
