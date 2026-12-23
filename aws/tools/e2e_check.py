"""End-to-end check of the dmf-test stack in ap-northeast-3. Read-mostly; creates test users and data."""
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request

import boto3
from PIL import Image, ImageDraw, ImageFont

REGION = sys.argv[2] if len(sys.argv) > 2 else 'ap-northeast-3'
cf = boto3.client('cloudformation', region_name=REGION)
out = {o['OutputKey']: o['OutputValue'] for o in cf.describe_stacks(StackName=sys.argv[1] if len(sys.argv) > 1 else 'dmf-test')['Stacks'][0]['Outputs']}
API = out['ApiEndpoint']
DOMAIN = out['MailDomain']
POOL = out['UserPoolId']
s3 = boto3.client('s3', region_name=REGION)
ses = boto3.client('sesv2', region_name=REGION)
idp = boto3.client('cognito-idp', region_name=REGION)
RESULTS = []


def call(method, path, body=None, token=None, raw=None, headers=None, url=None):
    h = dict(headers or {})
    data = raw
    if body is not None:
        data = json.dumps(body).encode()
        h['Content-Type'] = 'application/json'
    if token:
        h['Authorization'] = f'Bearer {token}'
    req = urllib.request.Request(url or API + path, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            txt = r.read().decode() or '{}'
            return r.status, (json.loads(txt) if txt.strip().startswith('{') else txt)
    except urllib.error.HTTPError as e:
        txt = e.read().decode()
        try:
            return e.code, json.loads(txt)
        except ValueError:
            return e.code, txt


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + (f'  -- {detail}' if detail else ''), flush=True)


def wait_mail_code(addr_local, since, timeout=180):
    """Cognito sends the confirmation code to our own SES domain; read it from the raw bucket."""
    end = time.time() + timeout
    while time.time() < end:
        r = s3.list_objects_v2(Bucket=out['RawBucketName'], Prefix='mail/')
        for o in sorted(r.get('Contents', []), key=lambda x: x['LastModified'], reverse=True):
            if o['LastModified'].timestamp() < since:
                continue
            body = s3.get_object(Bucket=out['RawBucketName'], Key=o['Key'])['Body'].read().decode('utf-8', 'replace')
            if addr_local in body:
                import email
                msg = email.message_from_string(body)
                text = ''
                for p in msg.walk():
                    if not p.is_multipart():
                        text += (p.get_payload(decode=True) or b'').decode(p.get_content_charset() or 'utf-8', 'replace')
                m = re.search(r'(?<!\d)(\d{6})(?!\d)', text)
                if m:
                    return m.group(1)
        time.sleep(10)
    return None


def main():
    st, info = call('GET', '/info')
    check('GET /info', st == 200 and 'mail' in info.get('features', []), json.dumps(info, ensure_ascii=False))
    st, b = call('GET', '/sync')
    check('private route needs sign-in (401)', st == 401, str(st))

    stamp = str(int(time.time()))
    users = {}
    for who in ('a', 'b'):
        user = f'tester{who}{stamp}'
        mail = f'signup-{who}-{stamp}@{DOMAIN}'
        t0 = time.time() - 5
        st, b = call('POST', '/auth/signup', {'username': user, 'password': 'testpass123', 'email': mail})
        check(f'signup {who}', st == 201 and b.get('confirmationRequired') is True, json.dumps(b))
        code = wait_mail_code(f'signup-{who}-{stamp}', t0)
        check(f'confirmation code mail for {who} arrived through SES', code is not None, code or 'timeout')
        if code:
            st, b = call('POST', '/auth/confirm', {'username': user, 'confirmationCode': code})
            check(f'confirm {who}', st == 200, json.dumps(b))
        else:
            idp.admin_confirm_sign_up(UserPoolId=POOL, Username=user)
        st, b = call('POST', '/auth/signin', {'username': user, 'password': 'testpass123'})
        check(f'signin {who}', st == 200 and b.get('accessToken'), f"expiresIn={b.get('expiresIn')}")
        users[who] = {'user': user, 'token': b['accessToken'], 'refresh': b['refreshToken']}
    st, b = call('POST', '/auth/refresh', {'refreshToken': users['a']['refresh']})
    check('refresh token', st == 200 and b.get('accessToken'))
    st, b = call('POST', '/auth/signin', {'username': users['a']['user'], 'password': 'wrong-pass1'})
    check('wrong password rejected', st == 401, str(st))

    A, B = users['a']['token'], users['b']['token']
    st, mb = call('GET', '/mail/status', token=A)
    check('mail address issued', st == 200 and mb['address'].endswith('@' + DOMAIN), mb.get('address', '').split('@')[0])

    # 1) screenshot of a card usage list
    img = Image.new('RGB', (900, 700), 'white')
    d = ImageDraw.Draw(img)
    f = ImageFont.load_default(size=30)
    lines = ['RAKUTEN CARD  -  Usage details', '', '2026/12/20   SEVEN-ELEVEN SHIBUYA      1,280 JPY',
             '2026/12/21   UNIQLO GINZA               5,990 JPY', '2026/12/21   AMAZON.CO.JP               3,480 JPY',
             '', 'Total this month: 10,750 JPY']
    for i, line in enumerate(lines):
        d.text((40, 40 + i * 70), line, fill='black', font=f)
    buf = io.BytesIO()
    img.save(buf, 'PNG')
    st, up = call('POST', '/ingest/upload-url', {'contentType': 'image/png', 'kind': 'screenshot'}, token=A)
    check('upload URL issued', st == 200 and up.get('uploadUrl'))
    st, _ = call('PUT', '', raw=buf.getvalue(), headers={'Content-Type': 'image/png'}, url=up['uploadUrl'])
    check('screenshot uploaded to S3', st == 200, str(st))

    # 2) notification without the store name, same as one screenshot row -> should merge
    st, nj = call('POST', '/ingest/notification', {'app': '楽天カード', 'title': 'カード利用のお知らせ',
                                                   'text': '楽天カードのご利用がありました。ご利用金額 1,280円 セブン-イレブン 渋谷店',
                                                   'postedAt': '2026-12-20T12:34:00+09:00'}, token=A)
    check('notification accepted', st == 202, str(st))
    # 3) notification without amount -> draft
    st, nj2 = call('POST', '/ingest/notification', {'app': 'PayPay', 'title': 'PayPay',
                                                    'text': 'お支払いが完了しました', 'postedAt': '2026-12-22T09:00:00+09:00'}, token=A)
    # 4) a mail from an unknown sender (our own domain) -> review
    ses.send_email(FromEmailAddress=f'shop-test@{DOMAIN}', Destination={'ToAddresses': [mb['address']]},
                   Content={'Simple': {'Subject': {'Data': 'ご購入ありがとうございます'},
                                       'Body': {'Text': {'Data': '2026年12月22日 ご注文金額 2,750円 書店ブックス 新宿店'}}}})
    check('test mail sent to the user address', True)

    def job(jid):
        for _ in range(30):
            st, j = call('GET', f'/ingest/{jid}', token=A)
            if j.get('status') not in ('queued',):
                return j
            time.sleep(5)
        return j
    j1 = job(up['id'])
    check('screenshot processed by AI', j1.get('status') == 'done' and len(j1.get('transactionIds', [])) >= 3, json.dumps(j1, ensure_ascii=False))
    j2 = job(nj['id'])
    check('notification processed', j2.get('status') == 'done', json.dumps(j2, ensure_ascii=False))
    j3 = job(nj2['id'])
    check('notification without amount processed', j3.get('status') == 'done', json.dumps(j3, ensure_ascii=False))

    for _ in range(18):
        st, sa = call('GET', '/sync', token=A)
        if any('email' in r.get('sources', []) for r in sa.get('review_items', [])):
            break
        time.sleep(10)
    print(json.dumps(sa, ensure_ascii=False, indent=1))
    tx = sa['transactions']
    seven = [t for t in tx if t['amount'] == -1280]
    check('A: screenshot rows synced as transactions', len(tx) >= 3, f'{len(tx)} transactions')
    # Same purchase from two sources: merged, or (names in different scripts) held for review
    # pointing at the existing row. Never two confirmed rows.
    held = [r for r in sa['review_items'] if r['amount'] == -1280 and r.get('candidate_id') == (seven[0]['id'] if seven else None)]
    check('A: notification and screenshot of the same purchase are not double counted',
          len(seven) == 1 and (sorted(seven[0]['sources']) == ['notification', 'screenshot'] or len(held) == 1),
          json.dumps(seven + held, ensure_ascii=False))
    drafts = [r for r in sa['review_items'] if r['state'] == 'draft']
    check('A: notification without amount became a draft', len(drafts) >= 1)
    mails = [r for r in sa['review_items'] if 'email' in r.get('sources', [])]
    check('A: mail from unknown sender is waiting for review', len(mails) == 1 and mails[0]['amount'] == -2750,
          json.dumps(mails, ensure_ascii=False))
    st, mb2 = call('GET', '/mail/status', token=A)
    check('mail status shows last received', bool(mb2.get('lastReceivedAt')), mb2.get('lastReceivedAt') or '')

    st, sb = call('GET', '/sync', token=B)
    check('B cannot see A data', st == 200 and not sb['transactions'] and not sb['review_items'],
          f"{len(sb['transactions'])} tx / {len(sb['review_items'])} review")
    if mails:
        st, rv = call('POST', f"/review/{mails[0]['id']}", {'action': 'accept'}, token=B)
        check('B cannot accept A item', st == 404, str(st))
        st, rv = call('POST', f"/review/{mails[0]['id']}", {'action': 'accept'}, token=A)
        check('A accepts the mail item', st == 200 and rv['state'] == 'confirmed')
        st, s2 = call('GET', '/sync', {'cursor': None} and None, token=A, url=API + '/sync?cursor=' + sa['next_cursor'])
        check('incremental sync returns only the change', st == 200 and len(s2['transactions']) == 1
              and s2['transactions'][0]['amount'] == -2750, f"{len(s2['transactions'])} tx")
    fails = [r for r in RESULTS if not r[1]]
    print(f'\n{len(RESULTS) - len(fails)}/{len(RESULTS)} passed')
    sys.exit(1 if fails else 0)


main()
