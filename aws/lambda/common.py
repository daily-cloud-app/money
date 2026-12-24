"""Shared helpers for the DailyMoneyFlow AWS backend (API, worker, setup)."""
import json
import os
import time
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import boto3

JST = timezone(timedelta(hours=9))
TABLE = os.environ.get('TABLE_NAME', '')
RAW_BUCKET = os.environ.get('RAW_BUCKET', '')

_ddb = None


def table():
    global _ddb
    if _ddb is None:
        _ddb = boto3.resource('dynamodb').Table(TABLE)
    return _ddb


def now_iso():
    return datetime.now(JST).isoformat(timespec='seconds')


def now_ms():
    return int(time.time() * 1000)


def new_id():
    return uuid.uuid4().hex


def user_pk(sub):
    return f'USER#{sub}'


def month_key(dt=None):
    return (dt or datetime.now(JST)).strftime('%Y%m')


def _json_default(o):
    """DynamoDB returns numbers as Decimal; whole numbers become int, others float."""
    if isinstance(o, Decimal):
        return int(o) if o == o.to_integral_value() else float(o)
    raise TypeError(f'Object of type {o.__class__.__name__} is not JSON serializable')


def response(status, body):
    return {
        'statusCode': status,
        'headers': {'Content-Type': 'application/json; charset=utf-8'},
        'body': json.dumps(body, ensure_ascii=False, default=_json_default),
    }


def error(status, code, message):
    return response(status, {'error': {'code': code, 'message': message}})


def usage_allowed(sub, limit):
    """Counts one AI job for this month. False when the monthly limit is reached."""
    if limit <= 0:
        table().update_item(
            Key={'pk': user_pk(sub), 'sk': f'USAGE#{month_key()}'},
            UpdateExpression='ADD jobs :one',
            ExpressionAttributeValues={':one': 1},
        )
        return True
    try:
        table().update_item(
            Key={'pk': user_pk(sub), 'sk': f'USAGE#{month_key()}'},
            UpdateExpression='ADD jobs :one',
            ConditionExpression='attribute_not_exists(jobs) OR jobs < :lim',
            ExpressionAttributeValues={':one': 1, ':lim': limit},
        )
        return True
    except table().meta.client.exceptions.ConditionalCheckFailedException:
        return False
