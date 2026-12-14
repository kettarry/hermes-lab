"""One synchronous echo through a trusted loopback forward to Hermes A2A 1.0."""
import argparse
from http.client import HTTPConnection, HTTPException
import json
from pathlib import Path
import re
import secrets
import sys
from uuid import uuid4


MAX_REPLY = 256 * 1024


def request(port, body=None, token=None):
    headers = {'A2A-Version': '1.0'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    # Direct connection: neither proxy settings nor Location affect the destination.
    client = HTTPConnection('127.0.0.1', port, timeout=150 if body and body['method'] == 'SendMessage' else 15)
    try:
        if body is None:
            client.request('GET', '/.well-known/agent-card.json', headers=headers)
        else:
            headers['Content-Type'] = 'application/json'
            client.request('POST', '/', json.dumps(body), headers)
        response = client.getresponse()
        if body is not None and token is None:
            if response.status != 401:
                raise ValueError
            return {}
        if response.status != 200:
            raise ValueError
        raw = response.read(MAX_REPLY + 1)
        if len(raw) > MAX_REPLY or response.length:
            raise ValueError
        return obj(json.loads(raw))
    finally:
        client.close()


def obj(value):
    if not isinstance(value, dict):
        raise ValueError
    return value


def rpc(port, method, params, token=None):
    rpc_id = uuid4().hex
    reply = request(port, {'jsonrpc': '2.0', 'id': rpc_id, 'method': method, 'params': params}, token)
    if token is None:
        return {}
    if reply.get('jsonrpc') != '2.0' or reply.get('id') != rpc_id or 'error' in reply:
        raise ValueError
    return obj(reply.get('result'))


def check_echo(task, nonce):
    status = obj(task['status'])
    if status['state'] != 'TASK_STATE_COMPLETED':
        raise ValueError
    replies = task.get('artifacts', [])
    if not isinstance(replies, list):
        raise ValueError
    if not replies:
        message = obj(status['message'])
        if message.get('role') != 'ROLE_AGENT':
            raise ValueError
        replies = [message]
    if len(replies) != 1:
        raise ValueError
    parts = obj(replies[0])['parts']
    if not isinstance(parts, list) or len(parts) != 1 or obj(parts[0])['text'] != nonce:
        raise ValueError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, required=True)
    parser.add_argument('--agent', required=True)
    parser.add_argument('--token-file', type=Path, required=True)
    args = parser.parse_args()
    port = args.port
    if not 1 <= port <= 65535:
        parser.error('--port must be in 1..65535')

    step = 'token file'
    try:
        token = args.token_file.read_text(encoding='ascii').removesuffix('\n')
        if not re.fullmatch(r'[!-~]+', token):
            raise ValueError
        step = 'agent card'
        card = request(port)
        if card['name'] != args.agent or not isinstance(card['description'], str) or not card['description'].strip():
            raise ValueError
        if not any(obj(i).get('protocolBinding') == 'JSONRPC' and i.get('protocolVersion') == '1.0'
                   and not i.get('tenant') for i in card['supportedInterfaces']):
            raise ValueError
        step = 'anonymous ListTasks (expected 401)'
        rpc(port, 'ListTasks', {'pageSize': 1})
        step = 'authenticated ListTasks'
        if not isinstance(rpc(port, 'ListTasks', {'pageSize': 1}, token)['tasks'], list):
            raise ValueError
        step = 'SendMessage (outcome uncertain; do not resend)'
        nonce = secrets.token_hex(12)
        message = {'messageId': uuid4().hex, 'role': 'ROLE_USER',
                   'parts': [{'text': f'Reply with only this exact text: {nonce}'}]}
        sent = obj(rpc(port, 'SendMessage', {'message': message}, token)['task'])
        task_id = sent['id']
        if not re.fullmatch(r'[a-zA-Z0-9_-]{1,128}', task_id) or token in task_id:
            raise ValueError
        print(f'task_id={task_id}', flush=True)
        step = 'GetTask / completed echo'
        task = rpc(port, 'GetTask', {'id': task_id}, token)
        if task['id'] != task_id or obj(sent['status'])['state'] != 'TASK_STATE_COMPLETED':
            raise ValueError
        check_echo(task, nonce)
    except (OSError, HTTPException, ValueError, TypeError, KeyError, RecursionError):
        # Never print server-controlled error bodies, exception details or headers.
        print(f'Failed: {step}', file=sys.stderr)
        return 1
    print('OK: TASK_STATE_COMPLETED, exact echo')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
