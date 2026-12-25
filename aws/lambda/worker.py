"""Background processing: AI extraction and merging of the same purchase.

Inputs (all arrive through the SQS queue):
- S3 event for users/<sub>/ingest/<kind>/<job>.<ext> (screenshot, receipt, statement, notification)
- {"type": "mail", ...} sent by mail_handler for mail stored by SES under mail/<messageId>
"""
import base64
import email
import email.policy
import html
import json
import os
import re
import urllib.parse
from datetime import datetime, timedelta
from difflib import SequenceMatcher

import boto3
from boto3.dynamodb.conditions import Key

from common import JST, RAW_BUCKET, new_id, now_iso, now_ms, table, usage_allowed, user_pk

MODEL_ID = os.environ.get('MODEL_ID', '')
QUEUE_URL = os.environ.get('QUEUE_URL', '')
MONTHLY_LIMIT = int(os.environ.get('MONTHLY_JOB_LIMIT', '0') or 0)
MAX_BYTES = 10 * 1024 * 1024
AUTO_CONFIRM = 0.75

# Senders whose usage mails are taken as they are. Others still go through AI
# but land in "review" for the user to confirm.
KNOWN_SENDER_DOMAINS = (
    'rakuten-card.co.jp', 'vpass.ne.jp', 'smbc-card.com', 'jcb.co.jp', 'aeon.co.jp', 'eposcard.co.jp',
    'saisoncard.co.jp', 'americanexpress.com', 'mufg.jp', 'cr.mufg.jp', 'paypay-card.co.jp', 'paypay.ne.jp',
    'dcard.docomo.ne.jp', 'aupay.wallet.auone.jp', 'mizuhobank.co.jp', 'smbc.co.jp', 'rakuten-bank.co.jp',
    'sbishinseibank.co.jp', 'netbk.co.jp', 'jp-bank.japanpost.jp', 'amazon.co.jp', 'yodobashi.com',
)

_s3 = boto3.client('s3')
_bedrock = boto3.client('bedrock-runtime')
_sqs = boto3.client('sqs')

PROMPT = """あなたは家計簿アプリの取り込み担当です。渡された{what}から、お金の動きを読み取ってJSONだけを返してください。
出力形式(これ以外の文字は出さない):
{{"kind":"transaction|balance|receipt|none",
 "items":[{{"date":"YYYY-MM-DD","time":"HH:MM または null","amount":整数(支出は負、入金は正、円),
   "merchant":"店名や相手","method_hint":"カード名・決済サービス名 または null","account_hint":"口座名 または null",
   "confidence":0から1}}],
 "balance":{{"account_hint":"口座名","kind":"bank|cash|e_money|investment","amount":整数,"as_of":"YYYY-MM-DDTHH:MM:SS+09:00"}} または null,
 "receipt":{{"merchant":"店名","date":"YYYY-MM-DD","total":整数,"items":[{{"name":"品名","amount":整数,"quantity":整数}}]}} または null}}
ルール:
- 読み取れない値は推測せず null にする。金額が読めない明細は amount を null にする。
- 明細の一覧なら items に全件入れる。残高の画面なら balance を入れる。レシートなら receipt と、合計の支出1件を items に入れる。
- 広告やお知らせなど、お金の動きがないものは kind を none にする。
- 年が書かれていない日付(「12/23」など)は、画面のどこかに年(「2026年12月分」など)があればその年を使う。なければ、今日({today})を超えない最も近い日付になる年を使う(今日が12月なら、12月の日付は今年)。
- 年は印字された数字を1桁ずつ確認する(今日は {today})。今日から1年以上離れる年は読み間違いの可能性が高いので、もう一度確認する。
- レシートの金額は、支払うべき「合計」(税込)を使う。お預り・お釣り・小計・内税額・ポイント・クーポンの数字は使わない。
- レシートの店名は、店舗名の行(ロゴ・「○○店」)を使う。キャッチコピーや運営会社名は使わない。
- レシートの品名は、印字どおりに書き写す。読めない文字は推測で補わない。"""


def handler(event, context):
    failures = []
    for rec in event.get('Records', []):
        try:
            body = json.loads(rec['body'])
            if body.get('type') == 'mail':
                process_mail(body)
            else:
                for r in body.get('Records', []):
                    key = urllib.parse.unquote_plus(r['s3']['object']['key'])
                    process_upload(key, int(r['s3']['object'].get('size', 0)))
        except Exception as e:  # keep the batch going; SQS retries only this one
            print(f'failed {rec.get("messageId")}: {e!r}')
            failures.append({'itemIdentifier': rec['messageId']})
    return {'batchItemFailures': failures}


def mail_handler(event, context):
    """SES receipt rule (Lambda action). The mail itself is already in S3."""
    for rec in event.get('Records', []):
        ses = rec['ses']
        r = ses['receipt']
        _sqs.send_message(QueueUrl=QUEUE_URL, MessageBody=json.dumps({
            'type': 'mail',
            'messageId': ses['mail']['messageId'],
            'destinations': ses['mail'].get('destination', []),
            'verdicts': {k: r.get(f'{k}Verdict', {}).get('status') for k in ('spf', 'dkim', 'spam', 'virus')},
        }))


# ---- uploads -------------------------------------------------------------------

def process_upload(key, size):
    m = re.fullmatch(r'users/([^/]+)/ingest/([a-z]+)/([0-9a-f]{32})\.([a-z]+)', key)
    if not m:
        print(f'skip {key}')
        return
    sub, kind, job, ext = m.groups()
    if size > MAX_BYTES:
        return _job(sub, job, 'error', 'ファイルが大きすぎます(10MBまで)')
    if not usage_allowed(sub, MONTHLY_LIMIT):
        return _job(sub, job, 'limit', '今月の処理件数の上限に達しました')
    data = _s3.get_object(Bucket=RAW_BUCKET, Key=key)['Body'].read()
    today = datetime.now(JST).strftime('%Y-%m-%d')
    if kind == 'notification':
        n = json.loads(data)
        text = f"アプリ: {n.get('app')}\nタイトル: {n.get('title')}\n本文: {n.get('text')}\n受信: {n.get('postedAt')}"
        out = extract([{'text': text}], 'スマホの通知', today)
        fallback_day = (n.get('postedAt') or today)[:10]
        ids = merge(sub, 'notification', out, fallback_day, note=n.get('app', ''))
    else:
        if ext == 'pdf':
            block = {'document': {'format': 'pdf', 'name': 'statement', 'source': {'bytes': data}}}
        else:
            block = {'image': {'format': 'jpeg' if ext == 'jpg' else ext, 'source': {'bytes': data}}}
        what = {'receipt': 'レシートの画像', 'statement': '明細書(PDFや画像)'}.get(kind, '銀行・カード・決済アプリの画面のスクリーンショット')
        out = extract([block], what, today)
        ids = merge(sub, kind, out, today)
    _job(sub, job, 'done', '', ids)


def _job(sub, job, status, message='', ids=None):
    table().update_item(
        Key={'pk': user_pk(sub), 'sk': f'JOB#{job}'},
        UpdateExpression='SET #s=:s, message=:m, txn_ids=:i, finished_at=:f',
        ExpressionAttributeNames={'#s': 'status'},
        ExpressionAttributeValues={':s': status, ':m': message, ':i': ids or [], ':f': now_iso()})


# ---- mail ------------------------------------------------------------------------

def process_mail(msg):
    raw = _s3.get_object(Bucket=RAW_BUCKET, Key=f"mail/{msg['messageId']}")['Body'].read()
    mail = email.message_from_bytes(raw, policy=email.policy.default)
    v = msg.get('verdicts', {})
    if v.get('virus') == 'FAIL' or v.get('spam') == 'FAIL':
        print('dropped: spam/virus verdict')
        return
    if v.get('spf') != 'PASS' and v.get('dkim') != 'PASS':
        print('dropped: neither SPF nor DKIM passed')
        return
    for dest in msg.get('destinations', []):
        local = dest.split('@', 1)[0].lower()
        owner = table().get_item(Key={'pk': f'MAILBOX#{local}', 'sk': 'META'}).get('Item')
        if not owner:
            print('dropped: unknown mailbox')
            continue
        handle_user_mail(owner['sub'], mail)


def _body_text(mail):
    plain, htm = None, None
    for part in mail.walk():
        if part.is_multipart():
            continue
        ctype = part.get_content_type()
        try:
            content = part.get_content()
        except Exception:
            payload = part.get_payload(decode=True) or b''
            content = payload.decode(part.get_content_charset() or 'utf-8', 'replace')
        if ctype == 'text/plain' and plain is None:
            plain = content
        elif ctype == 'text/html' and htm is None:
            htm = content
    if plain:
        return plain
    if htm:
        t = re.sub(r'(?is)<(script|style).*?</\1>', ' ', htm)
        t = re.sub(r'(?s)<br\s*/?>|</p>|</tr>|</div>', '\n', t)
        return html.unescape(re.sub(r'(?s)<[^>]+>', ' ', t))
    return ''


def handle_user_mail(sub, mail):
    t = table()
    key = {'pk': user_pk(sub), 'sk': 'MAILBOX'}
    sender = str(mail.get('From', '')).lower()
    text = _body_text(mail)
    t.update_item(Key=key, UpdateExpression='SET last_received_at=:n', ExpressionAttributeValues={':n': now_iso()})
    if 'forwarding-noreply@google.com' in sender:
        code = re.search(r'(?<!\d)(\d{9})(?!\d)', text)
        link = re.search(r'https://mail(?:-settings)?\.google\.com/mail/[^\s<>"\']+', text)
        who = re.search(r'([\w.+-]+@(?:gmail|googlemail)\.com)', text)
        t.update_item(Key=key, UpdateExpression='SET fwd_code=:c, fwd_link=:l, fwd_from=:f, fwd_at=:a',
                      ExpressionAttributeValues={':c': code.group(1) if code else None,
                                                 ':l': link.group(0) if link else None,
                                                 ':f': who.group(1).lower() if who else None, ':a': now_iso()})
        return
    box = t.get_item(Key=key).get('Item') or {}
    trusted = any(sender.rstrip('>').endswith(d) or f'.{d}' in sender or f'@{d}' in sender
                  for d in KNOWN_SENDER_DOMAINS)
    fwd = str(mail.get('X-Forwarded-For', '')).lower()
    if box.get('fwd_from') and fwd and box['fwd_from'] not in fwd:
        trusted = False
    if not usage_allowed(sub, MONTHLY_LIMIT):
        print('monthly limit reached; mail kept unprocessed')
        return
    received = mail.get('Date')
    try:
        day = email.utils.parsedate_to_datetime(received).astimezone(JST).strftime('%Y-%m-%d')
    except Exception:
        day = datetime.now(JST).strftime('%Y-%m-%d')
    subject = str(mail.get('Subject', ''))
    out = extract([{'text': f'差出人: {sender}\n件名: {subject}\n\n{text[:15000]}'}], 'カード会社や銀行からのメール', day)
    merge(sub, 'email', out, day, force_review=not trusted, note=subject[:80])


# ---- AI ----------------------------------------------------------------------------

def extract(blocks, what, today):
    r = _bedrock.converse(
        modelId=MODEL_ID,
        messages=[{'role': 'user', 'content': blocks + [{'text': PROMPT.format(what=what, today=today)}]}],
        inferenceConfig={'maxTokens': 2000, 'temperature': 0},
    )
    text = ''.join(c.get('text', '') for c in r['output']['message']['content'])
    m = re.search(r'\{.*\}', text, re.S)
    if not m:
        raise ValueError(f'no JSON in model output: {text[:200]}')
    return json.loads(m.group(0))


# ---- merging the same purchase ------------------------------------------------------

def _norm(s):
    return re.sub(r'[\s\u3000・()（）株式会社]', '', (s or '').lower())


def _similar(a, b):
    a, b = _norm(a), _norm(b)
    if not a or not b:
        return False
    return a in b or b in a or SequenceMatcher(None, a, b).ratio() >= 0.5


def _date_is_odd(day):
    """True when the date is more than a year in the past or a month in the future."""
    try:
        gap = (datetime.fromisoformat(day).date() - datetime.now(JST).date()).days
    except ValueError:
        return True
    return gap < -366 or gap > 31


def _slug(s):
    return 'acct-' + base64.urlsafe_b64encode((s or '').strip().encode()).decode().rstrip('=')[:40]


def merge(sub, source, out, fallback_day, force_review=False, note=''):
    t = table()
    pk = user_pk(sub)
    stamp = now_ms()
    bal = out.get('balance')
    if isinstance(bal, dict) and isinstance(bal.get('amount'), int) and bal.get('account_hint'):
        t.put_item(Item={'pk': pk, 'sk': f'BAL#{_slug(bal["account_hint"])}', 'name': bal['account_hint'][:60],
                         'kind': bal.get('kind') if bal.get('kind') in ('bank', 'cash', 'e_money', 'investment') else 'bank',
                         'balance': bal['amount'], 'as_of': bal.get('as_of') or now_iso(), 'updated': stamp})
    existing = [i for i in t.query(KeyConditionExpression=Key('pk').eq(pk) & Key('sk').begins_with('TXN#'))['Items']
                if i.get('state') != 'discarded']
    receipt = out.get('receipt') if isinstance(out.get('receipt'), dict) else None
    ids = []
    # One stored row matches at most one row of this input, and rows created while
    # processing this input are never matched again. Two identical rows of one
    # statement (same day, amount and name) are two transactions, while uploading
    # the same statement again still lands on the rows stored the first time.
    used = set()
    for it in out.get('items') or []:
        amount = it.get('amount') if isinstance(it.get('amount'), int) else None
        day = it.get('date') if isinstance(it.get('date'), str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', it['date']) else fallback_day
        merchant = (it.get('merchant') or note or '')[:80]
        conf = float(it.get('confidence') or 0)
        same = None
        if amount is not None:
            for e in existing:
                if e['sk'] in used or int(e.get('amount') or 0) != amount:
                    continue
                gap = abs((datetime.fromisoformat(e['date']) - datetime.fromisoformat(day)).days)
                if gap <= 2:
                    same = e if _similar(e.get('merchant'), merchant) or not merchant else (same or {'_maybe': e})
                    if '_maybe' not in same:
                        break
        if same and '_maybe' not in same:
            upd = 'SET sources=list_append(if_not_exists(sources,:e),:s), updated=:u'
            vals = {':s': [source], ':e': [], ':u': stamp}
            if source == 'receipt' and receipt:
                upd += ', receipt_items=:r'
                vals[':r'] = [{'name': str(x.get('name', ''))[:60], 'amount': int(x.get('amount') or 0),
                               'quantity': int(x.get('quantity') or 1)} for x in receipt.get('items') or []][:100]
            if same.get('state') == 'draft':
                upd += ', #st=:c, was_confirmed=:t'
                vals[':c'] = 'confirmed'
                vals[':t'] = True
                t.update_item(Key={'pk': pk, 'sk': same['sk']}, UpdateExpression=upd,
                              ExpressionAttributeNames={'#st': 'state'}, ExpressionAttributeValues=vals)
            else:
                t.update_item(Key={'pk': pk, 'sk': same['sk']}, UpdateExpression=upd, ExpressionAttributeValues=vals)
            used.add(same['sk'])
            ids.append(same['sk'][4:])
            continue
        tid = new_id()
        odd_date = _date_is_odd(day)
        receipt_total = receipt.get('total') if receipt and isinstance(receipt.get('total'), int) else None
        if amount is None:
            state, reason = 'draft', '金額が読み取れませんでした'
        elif odd_date:
            state, reason = 'review', '日付が今日から離れています。読み取りを確認してください'
        elif source == 'receipt' and receipt_total is not None and abs(receipt_total) != abs(amount):
            state, reason = 'review', 'レシートの合計と金額が一致しません。確認してください'
        elif same:
            state, reason = 'review', '同じ金額の取引があります。同じ買い物かを確認してください'
        elif force_review:
            state, reason = 'review', '登録されていない差出人のメールです'
        elif conf < AUTO_CONFIRM:
            state, reason = 'review', '読み取りの確からしさが低めです'
        else:
            state, reason = 'confirmed', ''
        item = {'pk': pk, 'sk': f'TXN#{tid}', 'date': day, 'time': it.get('time'), 'amount': amount,
                'merchant': merchant, 'method_hint': it.get('method_hint'), 'account_hint': it.get('account_hint'),
                'confidence': str(round(conf, 2)), 'sources': [source], 'state': state, 'reason': reason,
                'created_at': now_iso(), 'updated': stamp, 'was_confirmed': state == 'confirmed'}
        if same:
            item['candidate_id'] = same['_maybe']['sk'][4:]
        hint = it.get('account_hint')
        if hint and any(e for e in [_slug(hint)]):
            acct = t.get_item(Key={'pk': pk, 'sk': f'BAL#{_slug(hint)}'}).get('Item')
            if acct:
                item['account_id'] = _slug(hint)
        if source == 'receipt' and receipt:
            item['receipt_items'] = [{'name': str(x.get('name', ''))[:60], 'amount': int(x.get('amount') or 0),
                                      'quantity': int(x.get('quantity') or 1)} for x in receipt.get('items') or []][:100]
        t.put_item(Item={k: v for k, v in item.items() if v is not None})
        existing.append(item)
        used.add(item['sk'])
        ids.append(tid)
    return ids
