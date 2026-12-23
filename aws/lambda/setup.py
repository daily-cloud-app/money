"""CloudFormation custom resource: things CloudFormation cannot do by itself.

- Activates this stack's SES receipt rule set (only one can be active per region),
  and deactivates it again when the stack is deleted.
- Empties the buckets on stack deletion so that a single delete-stack removes everything.
"""
import json
import urllib.request

import boto3


def send(event, context, status, data=None, reason=''):
    body = json.dumps({
        'Status': status,
        'Reason': reason or f'See CloudWatch log stream {context.log_stream_name}',
        'PhysicalResourceId': event.get('PhysicalResourceId') or f"{event['LogicalResourceId']}-setup",
        'StackId': event['StackId'],
        'RequestId': event['RequestId'],
        'LogicalResourceId': event['LogicalResourceId'],
        'Data': data or {},
    }).encode()
    req = urllib.request.Request(event['ResponseURL'], data=body, method='PUT',
                                 headers={'Content-Type': '', 'Content-Length': str(len(body))})
    urllib.request.urlopen(req, timeout=30)


def empty_bucket(name):
    if not name:
        return
    bucket = boto3.resource('s3').Bucket(name)
    try:
        bucket.object_versions.delete()
        bucket.objects.all().delete()
    except Exception as e:
        print(f'empty {name}: {e!r}')


def handler(event, context):
    props = event.get('ResourceProperties', {})
    rule_set = props.get('RuleSetName', '')
    ses = boto3.client('ses')
    try:
        if event['RequestType'] in ('Create', 'Update'):
            if rule_set:
                active = ses.describe_active_receipt_rule_set().get('Metadata', {}).get('Name')
                if active and active != rule_set:
                    return send(event, context, 'FAILED', reason=(
                        f'Another SES receipt rule set "{active}" is already active in this region. '
                        'Only one can be active. Deactivate it or deploy with mail receiving disabled.'))
                ses.set_active_receipt_rule_set(RuleSetName=rule_set)
            return send(event, context, 'SUCCESS')
        # Delete
        if rule_set:
            active = ses.describe_active_receipt_rule_set().get('Metadata', {}).get('Name')
            if active == rule_set:
                ses.set_active_receipt_rule_set()
        for b in props.get('Buckets', []):
            empty_bucket(b)
        return send(event, context, 'SUCCESS')
    except Exception as e:
        print(f'setup failed: {e!r}')
        # Never block a stack deletion on cleanup trouble.
        return send(event, context, 'SUCCESS' if event['RequestType'] == 'Delete' else 'FAILED', reason=str(e)[:200])
