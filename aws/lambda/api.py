"""HTTP API for DailyMoneyFlow (API Gateway HTTP API, payload v2).

Public:  GET /info, POST /auth/*
Private (Cognito JWT): GET /sync, POST /ingest/upload-url, POST /ingest/notification,
         GET /ingest/{id}, GET /mail/status, POST /mail/rotate, POST /review/{id}
"""
import json
import os
import re
import secrets
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key
from botocore.config import Config

from common import RAW_BUCKET, error, new_id, now_iso, now_ms, response, table, user_pk

APP_NAME = os.environ.get('APP_NAME', 'DailyMoneyFlow')
VERSION = '0.1.0'
CLIENT_ID = os.environ.get('USER_POOL_CLIENT_ID', '')
MAIL_DOMAIN = os.environ.get('MAIL_DOMAIN', '')
UPLOAD_TYPES = {
    'image/jpeg': 'jpg',
    'image/png': 'png',
    'image/webp': 'webp',
    'application/pdf': 'pdf',
}
INGEST_KINDS = {'screenshot', 'receipt', 'statement'}

_cognito = boto3.client('cognito-idp')
# Regional endpoint: presigned URLs for a new bucket must not go through the global
# endpoint, which answers 307 until the bucket name has propagated.
_REGION = os.environ.get('AWS_REGION', 'ap-northeast-1')
_s3 = boto3.client('s3', region_name=_REGION, endpoint_url=f'https://s3.{_REGION}.amazonaws.com',
                   config=Config(signature_version='s3v4', s3={'addressing_style': 'virtual'}))


def handler(event, context):
    method = event.get('requestContext', {}).get('http', {}).get('method', 'GET')
    path = event.get('rawPath', '/')
    stage = event.get('requestContext', {}).get('stage', '')
    if stage and stage != '$default' and path.startswith(f'/{stage}/'):
        path = path[len(stage) + 1:]
    try:
        body = json.loads(event.get('body') or '{}') if method in ('POST', 'PUT') else {}
        if not isinstance(body, dict):
            return error(400, 'ValidationError', 'JSON object is required')
    except (ValueError, TypeError):
        return error(400, 'ValidationError', 'Body is not valid JSON')

    try:
        if method == 'GET' and path == '/info':
            return info()
        if path.startswith('/auth/') and method == 'POST':
            return auth(path[len('/auth/'):], body)
        sub = _sub(event)
        if not sub:
            return error(401, 'Unauthorized', 'Sign in is required')
        if method == 'GET' and path == '/sync':
            return sync(sub, event.get('queryStringParameters') or {})
        if method == 'POST' and path == '/ingest/upload-url':
            return upload_url(sub, body)
        if method == 'POST' and path == '/ingest/notification':
            return notification(sub, body)
        m = re.fullmatch(r'/ingest/([0-9a-f]{32})', path)
        if method == 'GET' and m:
            return job_status(sub, m.group(1))
        if method == 'GET' and path == '/mail/status':
            return mail_status(sub)
        if method == 'POST' and path == '/mail/rotate':
            return mail_rotate(sub)
        m = re.fullmatch(r'/review/([0-9a-f]{32})', path)
        if method == 'POST' and m:
            return review(sub, m.group(1), body)
        return error(404, 'NotFound', f'{method} {path} is not supported')
    except _cognito.exceptions.UsernameExistsException:
        return error(409, 'UsernameExists', 'This username is already registered')
    except (_cognito.exceptions.NotAuthorizedException, _cognito.exceptions.UserNotFoundException):
        return error(401, 'NotAuthorized', 'Incorrect username or password')
    except _cognito.exceptions.UserNotConfirmedException:
        return error(403, 'UserNotConfirmed', 'Confirm the account with the code sent by email')
    except (_cognito.exceptions.CodeMismatchException, _cognito.exceptions.ExpiredCodeException):
        return error(400, 'InvalidCode', 'The confirmation code is wrong or expired')
    except (_cognito.exceptions.InvalidPasswordException, _cognito.exceptions.InvalidParameterException) as e:
        return error(400, 'ValidationError', str(e).split(':', 1)[-1].strip())
    except _cognito.exceptions.TooManyRequestsException:
        return error(429, 'TooManyRequests', 'Too many requests. Try again later')


def _sub(event):
    claims = (event.get('requestContext', {}).get('authorizer', {}).get('jwt', {}).get('claims', {}))
    return claims.get('sub')


def _need(body, *names):
    missing = [n for n in names if not isinstance(body.get(n), str) or not body.get(n).strip()]
    if missing:
        raise _Missing(missing)


class _Missing(Exception):
    pass


# ---- server info and auth (same shape as Daily Cloud Photo / Video) ----------

def info():
    features = ['sync', 'ingest', 'notification', 'review']
    if MAIL_DOMAIN:
        features.append('mail')
    return response(200, {
        'name': APP_NAME,
        'version': VERSION,
        'signupFields': ['username', 'password', 'email'],
        'features': features,
        'adminCanReadData': True,
    })


def auth(action, body):
    try:
        if action == 'signup':
            _need(body, 'username', 'password', 'email')
            r = _cognito.sign_up(
                ClientId=CLIENT_ID,
                Username=body['username'].strip(),
                Password=body['password'],
                UserAttributes=[{'Name': 'email', 'Value': body['email'].strip()}],
            )
            return response(201, {
                'message': 'User created. Confirmation may be required.',
                'confirmationRequired': not r.get('UserConfirmed', False),
            })
        if action == 'confirm':
            _need(body, 'username', 'confirmationCode')
            _cognito.confirm_sign_up(
                ClientId=CLIENT_ID, Username=body['username'].strip(),
                ConfirmationCode=body['confirmationCode'].strip())
            return response(200, {'message': 'User confirmed.'})
        if action == 'signin':
            _need(body, 'username', 'password')
            r = _cognito.initiate_auth(
                ClientId=CLIENT_ID, AuthFlow='USER_PASSWORD_AUTH',
                AuthParameters={'USERNAME': body['username'].strip(), 'PASSWORD': body['password']})
            a = r['AuthenticationResult']
            return response(200, {
                'accessToken': a['AccessToken'],
                'refreshToken': a['RefreshToken'],
                'expiresIn': a['ExpiresIn'],
            })
        if action == 'refresh':
            _need(body, 'refreshToken')
            r = _cognito.initiate_auth(
                ClientId=CLIENT_ID, AuthFlow='REFRESH_TOKEN_AUTH',
                AuthParameters={'REFRESH_TOKEN': body['refreshToken']})
            a = r['AuthenticationResult']
            return response(200, {'accessToken': a['AccessToken'], 'expiresIn': a['ExpiresIn']})
        if action == 'forgot-password':
            _need(body, 'username')
            _cognito.forgot_password(ClientId=CLIENT_ID, Username=body['username'].strip())
            return response(200, {'message': 'Confirmation code sent.'})
        if action == 'reset-password':
            _need(body, 'username', 'confirmationCode', 'newPassword')
            _cognito.confirm_forgot_password(
                ClientId=CLIENT_ID, Username=body['username'].strip(),
                ConfirmationCode=body['confirmationCode'].strip(), Password=body['newPassword'])
            return response(200, {'message': 'Password reset successful.'})
    except _Missing as e:
        return error(400, 'ValidationError', f'Required: {", ".join(e.args[0])}')
    return error(404, 'NotFound', f'/auth/{action} is not supported')


# ---- ingest ------------------------------------------------------------------

def upload_url(sub, body):
    ctype = body.get('contentType')
    kind = body.get('kind', 'screenshot')
    if ctype not in UPLOAD_TYPES:
        return error(400, 'ValidationError', f'contentType must be one of {sorted(UPLOAD_TYPES)}')
    if kind not in INGEST_KINDS:
        return error(400, 'ValidationError', f'kind must be one of {sorted(INGEST_KINDS)}')
    job = new_id()
    key = f'users/{sub}/ingest/{kind}/{job}.{UPLOAD_TYPES[ctype]}'
    url = _s3.generate_presigned_url(
        'put_object', Params={'Bucket': RAW_BUCKET, 'Key': key, 'ContentType': ctype}, ExpiresIn=600)
    _put_job(sub, job, kind)
    return response(200, {'id': job, 'uploadUrl': url, 'contentType': ctype, 'expiresIn': 600,
                          'maxBytes': 10 * 1024 * 1024})


def notification(sub, body):
    text = body.get('text')
    if not isinstance(text, str) or not text.strip():
        return error(400, 'ValidationError', 'text is required')
    job = new_id()
    payload = {
        'app': str(body.get('app', ''))[:100],
        'title': str(body.get('title', ''))[:300],
        'text': text[:2000],
        'postedAt': str(body.get('postedAt', now_iso()))[:40],
    }
    _put_job(sub, job, 'notification')
    _s3.put_object(Bucket=RAW_BUCKET, Key=f'users/{sub}/ingest/notification/{job}.json',
                   Body=json.dumps(payload, ensure_ascii=False).encode(), ContentType='application/json')
    return response(202, {'id': job})


def _put_job(sub, job, kind):
    table().put_item(Item={'pk': user_pk(sub), 'sk': f'JOB#{job}', 'kind': kind, 'status': 'queued',
                           'created_at': now_iso(), 'ttl': int(now_ms() / 1000) + 30 * 86400})


def job_status(sub, job):
    it = table().get_item(Key={'pk': user_pk(sub), 'sk': f'JOB#{job}'}).get('Item')
    if not it:
        return error(404, 'NotFound', 'No such job')
    return response(200, {'id': job, 'kind': it['kind'], 'status': it['status'],
                          'message': it.get('message', ''), 'transactionIds': it.get('txn_ids', [])})


# ---- mail ----------------------------------------------------------------------

def _mailbox(sub, rotate=False):
    t = table()
    cur = t.get_item(Key={'pk': user_pk(sub), 'sk': 'MAILBOX'}).get('Item')
    if cur and not rotate:
        return cur
    local = 'in-' + secrets.token_hex(16)
    item = {'pk': user_pk(sub), 'sk': 'MAILBOX', 'local': local, 'address': f'{local}@{MAIL_DOMAIN}',
            'created_at': now_iso()}
    t.put_item(Item={'pk': f'MAILBOX#{local}', 'sk': 'META', 'sub': sub})
    t.put_item(Item=item)
    if cur:
        t.delete_item(Key={'pk': f'MAILBOX#{cur["local"]}', 'sk': 'META'})
    return item


def mail_status(sub):
    if not MAIL_DOMAIN:
        return error(403, 'FeatureDisabled', 'Mail receiving is not set up on this server')
    m = _mailbox(sub)
    return response(200, {
        'address': m['address'],
        'forwardingConfirmation': {
            'code': m.get('fwd_code'), 'link': m.get('fwd_link'), 'from': m.get('fwd_from'),
            'receivedAt': m.get('fwd_at'),
        } if m.get('fwd_at') else None,
        'lastReceivedAt': m.get('last_received_at'),
    })


def mail_rotate(sub):
    if not MAIL_DOMAIN:
        return error(403, 'FeatureDisabled', 'Mail receiving is not set up on this server')
    m = _mailbox(sub, rotate=True)
    return response(200, {'address': m['address']})


# ---- review and sync -------------------------------------------------------------

def review(sub, tid, body):
    action = body.get('action')
    t = table()
    key = {'pk': user_pk(sub), 'sk': f'TXN#{tid}'}
    it = t.get_item(Key=key).get('Item')
    if not it:
        return error(404, 'NotFound', 'No such item')
    stamp = now_ms()
    if action == 'discard':
        t.update_item(Key=key, UpdateExpression='SET #s=:s, updated=:u',
                      ExpressionAttributeNames={'#s': 'state'},
                      ExpressionAttributeValues={':s': 'discarded', ':u': stamp})
    elif action == 'accept':
        amount = body.get('amount', it.get('amount'))
        if isinstance(amount, Decimal) and amount == int(amount):  # DynamoDB numbers come back as Decimal
            amount = int(amount)
        if isinstance(amount, bool) or not isinstance(amount, int) or amount == 0:
            return error(400, 'ValidationError', 'amount (non-zero integer yen) is required')
        t.update_item(Key=key, UpdateExpression='SET #s=:s, amount=:a, updated=:u, was_confirmed=:t',
                      ExpressionAttributeNames={'#s': 'state'},
                      ExpressionAttributeValues={':s': 'confirmed', ':a': amount, ':u': stamp, ':t': True})
    else:
        return error(400, 'ValidationError', 'action must be accept or discard')
    return response(200, {'id': tid, 'state': 'discarded' if action == 'discard' else 'confirmed'})


INBOX_ACCOUNT = 'cloud-inbox'


def _items(sub):
    t = table()
    out, start = [], None
    while True:
        kw = {'KeyConditionExpression': Key('pk').eq(user_pk(sub))}
        if start:
            kw['ExclusiveStartKey'] = start
        r = t.query(**kw)
        out += r['Items']
        start = r.get('LastEvaluatedKey')
        if not start:
            return out


def sync(sub, qs):
    try:
        since = int(qs.get('cursor') or 0)
    except ValueError:
        return error(400, 'ValidationError', 'cursor is invalid')
    items = _items(sub)
    latest = max([int(i.get('updated', 0)) for i in items] + [since])
    accounts = [{
        'id': INBOX_ACCOUNT, 'name': 'クラウド取り込み', 'kind': 'e_money', 'currency': 'JPY',
        'balance': 0, 'balance_as_of': '2000-01-01T00:00:00+09:00',
    }]
    txns, reviews = [], []
    for i in items:
        sk = i['sk']
        if sk.startswith('BAL#') and int(i.get('updated', 0)) > since:
            accounts.append({'id': sk[4:], 'name': i['name'], 'kind': i.get('kind', 'bank'), 'currency': 'JPY',
                             'balance': int(i['balance']), 'balance_as_of': i['as_of']})
        if not sk.startswith('TXN#') or int(i.get('updated', 0)) <= since:
            continue
        state = i.get('state')
        base = {'id': sk[4:], 'date': i['date'], 'amount': int(i.get('amount') or 0),
                'description': i.get('merchant', ''), 'sources': i.get('sources', [])}
        if state == 'confirmed':
            txns.append({**base, 'account_id': i.get('account_id', INBOX_ACCOUNT),
                         'kind': 'income' if base['amount'] > 0 else 'expense', 'status': 'posted',
                         'posted_at': i.get('created_at'), 'method_hint': i.get('method_hint'),
                         'receipt_items': i.get('receipt_items')})
        elif state in ('review', 'draft'):
            reviews.append({**base, 'state': state, 'reason': i.get('reason', ''),
                            'candidate_id': i.get('candidate_id')})
        elif state == 'discarded' and i.get('was_confirmed'):
            # Only items the app may already hold are sent as cancelled.
            txns.append({**base, 'account_id': i.get('account_id', INBOX_ACCOUNT),
                         'kind': 'income' if base['amount'] > 0 else 'expense', 'status': 'cancelled'})
    return response(200, {
        'schema_version': 1,
        'accounts': accounts,
        'transactions': txns,
        'review_items': reviews,
        'next_cursor': str(latest),
        'has_more': False,
    })
