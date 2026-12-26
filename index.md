---
title: Daily Money Flow
description: A privacy-first app for assets, household ledger, scheduled payments and balances.
lang: en
---

# Daily Money Flow

A privacy-first app for assets, household ledger, scheduled payments and balances.  
*資産・家計簿・予定・残高を、端末内で管理するプライバシー重視の家計管理アプリ。*

- [English](#english)
- [日本語](#日本語)

---

## English

**Daily Money Flow** is an Android app that brings your assets, household ledger, scheduled payments and balances into one place, so you can see in advance when an account is about to run short.

Your data is stored in a database on your device. The app contains no advertising, tracking, or analytics SDKs, and the developer does not operate any server for it.

### Main features

The app has four tabs.

- **Assets** — Total assets, a breakdown by category, and balances per account. Record transfers, bank transfers and deposits between accounts
- **Ledger** — Add entries by hand, import a CSV file (UTF-8 or Shift_JIS), and manage payment methods and recurring income and expenses
- **Schedule** — Track payments and pending refunds with due dates, and get on-device reminders the day before and on the due day
- **Balance** — A forecast of balances up to the end of next month, with shortfalls highlighted, and a chart of how your balances have changed. Recurring transfers between accounts can be set up here

### Guest and cloud accounts

- **Guest** — Works right away with no sign-up. Your data stays only on this device.
- **Your own cloud (optional)** — If you or your administrator prepared a cloud endpoint, register its URL in Settings, create an account and sign in (account registration is optional), and the app can sync data from it. Data on that endpoint can be viewed by its administrator, and the app shows a notice when so. The developer's servers never receive your data.
- **Not yet in the app** — Reading receipts, screenshots, notifications and forwarded email with generative AI is a cloud-side design; the app does not send these yet. Receipts are entered by hand for now.

An optional backend you can deploy to your own AWS account is provided in [`aws/`](./aws/README.md). The app also works without it.

### Notes

- Japanese yen only.
- Forecasts are estimates. Business days are Monday to Friday, and Japanese public holidays are not taken into account.

### Privacy

Please review the [Privacy Policy](./PRIVACY.md) for details.

### Contact

For questions or issues, please use [GitHub Issues](https://github.com/daily-cloud-app/money/issues).

---

## 日本語

**Daily Money Flow** は、資産・家計簿・予定（支払い）・残高をひとつにまとめ、口座の残高が足りなくなる日を事前に確認できるAndroidアプリです。

入力したデータは端末内のデータベースに保存されます。広告SDK、トラッキング、アナリティクスSDKは使用しておらず、開発者がこのアプリのためのサーバーを運用することもありません。

### 主な機能

アプリは4つのタブで構成されています。

- **資産** — 総資産、カテゴリ別の内訳、口座別の残高を表示。口座間の振替・振込・入金も記録できます
- **家計簿** — 手入力、CSV取込（UTF-8 / Shift_JIS）で取引を記録。支払い方法や、定期的な収入・支出も管理できます
- **予定** — 支払い・返金待ちを期限つきで管理し、期限の前日と当日に端末内の通知でお知らせ
- **残高** — 翌月末までの残高の予測（不足を強調）と、実際の残高の推移グラフ。口座間の定期振替もここから設定できます

### ゲストとクラウドのアカウント

- **ゲスト** — 登録なしですぐに使えます。データはこの端末の中だけに保存されます。
- **ご自身のクラウド（任意）** — 利用者ご自身（または管理者）がクラウドのエンドポイントを用意している場合、設定でそのURLを登録し、アカウントを作成してログインすると（登録は任意）、そこからデータを同期できます。そのエンドポイントの管理者は保存されたデータを閲覧でき、アプリはその旨を画面に表示します。開発者のサーバーがデータを受け取ることはありません。
- **アプリではまだ利用できないもの** — レシート・スクリーンショット・通知・転送メールを生成AIで読み取る機能は、クラウド側の設計です。アプリからの送信はまだ行いません。レシートは今のところ手入力です。

ご自身のAWSアカウントにデプロイできる任意のバックエンドを[`aws/`](./aws/README.md)で公開しています。なくてもアプリは使えます。

### ご注意

- 日本円のみに対応しています。
- 残高予測は見込みです。営業日は月〜金で計算し、日本の祝日は考慮していません。

### プライバシー

詳しくは[プライバシーポリシー](./PRIVACY.md)をご確認ください。

### お問い合わせ

不具合やご質問は[GitHub Issues](https://github.com/daily-cloud-app/money/issues)からご連絡ください。
