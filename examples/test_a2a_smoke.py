import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest


class Fixture(HTTPServer):
    calls: list
    case: str
    echo: str


class Peer(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def reply(self, body, status=200):
        self.send_response(status)
        if status == 307:
            self.send_header('Location', '/redirect')
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def do_GET(self):
        assert isinstance(self.server, Fixture)
        self.server.calls.append((self.path, self.headers, {}))
        self.reply({'name': 'other' if self.server.case == 'name' else 'nord',
                    'description': 'fixture', 'supportedInterfaces': [{
                        'protocolBinding': 'JSONRPC', 'protocolVersion': '1.0',
                        'url': f'http://127.0.0.1:{self.server.server_port}/unused'}]})

    def do_POST(self):
        peer = self.server
        assert isinstance(peer, Fixture)
        req = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        peer.calls.append((self.path, self.headers, req))
        if self.path != '/':
            return self.reply({}, 404)
        if not self.headers.get('Authorization'):
            return self.reply({}, 200 if peer.case == 'open' else 401)
        rpc = {'jsonrpc': '2.0', 'id': req['id']}
        result: dict
        if req['method'] == 'ListTasks':
            if peer.case == 'redirect':
                return self.reply({}, 307)
            if peer.case == 'error':
                return self.reply(dict(rpc, error={'message': self.headers['Authorization']}))
            result = {'tasks': []}
        elif req['method'] == 'SendMessage':
            if peer.case == 'disconnect':
                return
            peer.echo = req['params']['message']['parts'][0]['text'].split()[-1]
            result = {'task': {'id': 'job-1', 'status': {'state': 'TASK_STATE_COMPLETED'}}}
            if peer.case == 'rpc-id':
                rpc['id'] = None
            if peer.case == 'reflection':
                result['task']['id'] = self.headers['Authorization'].split()[-1]
        else:
            state = 'TASK_STATE_INPUT_REQUIRED' if peer.case == 'state' else 'TASK_STATE_COMPLETED'
            text = peer.echo + '!' if peer.case == 'echo' else peer.echo
            parts = [{'text': text}]
            if peer.case == 'message':
                result = {'id': 'job-1', 'status': {'state': state, 'message': {'role': 'ROLE_AGENT', 'parts': parts}}}
            else:
                result = {'id': 'job-1', 'status': {'state': state}, 'artifacts': [{'parts': parts}]}
        self.reply(dict(rpc, result=result))


class Smoke(unittest.TestCase):
    def invoke(self, case):
        fixture_value = 'A2A-UNIT-TEST-ONLY-NOT-A-SECRET'
        with tempfile.TemporaryDirectory() as folder, Fixture(('127.0.0.1', 0), Peer) as peer:
            path = Path(folder) / 'input'
            path.write_text(fixture_value + ('\nextra' if case == 'lines' else '\n'), encoding='ascii')
            peer.case, peer.calls = case, []
            thread = threading.Thread(target=peer.serve_forever, args=(0.01,))
            thread.start()
            try:
                run = subprocess.run([sys.executable, str(Path(__file__).with_name('a2a_smoke.py')),
                                      '--port', str(peer.server_port), '--agent', 'nord', '--token-file', str(path)],
                                     capture_output=True, text=True, timeout=10)
            finally:
                peer.shutdown()
                thread.join()
        self.assertNotIn(fixture_value, run.stdout + run.stderr)
        for i, (url, headers, body) in enumerate(peer.calls):
            self.assertEqual(url, '/' if i else '/.well-known/agent-card.json')
            self.assertNotIn(fixture_value, json.dumps(body))
            self.assertEqual(headers.get('Authorization'), f'Bearer {fixture_value}' if i >= 2 else None)
            if i:
                self.assertEqual(headers['A2A-Version'], '1.0')
                self.assertEqual(headers['Content-Type'], 'application/json')
                self.assertEqual(body['jsonrpc'], '2.0')
        self.calls = [body for _, _, body in peer.calls]
        self.output = run.stdout + run.stderr
        return run.returncode

    def test_round_trip(self):
        for case in ('artifact', 'message'):
            self.assertEqual(self.invoke(case), 0, self.output)
            self.assertEqual([x.get('method') for x in self.calls],
                             [None, 'ListTasks', 'ListTasks', 'SendMessage', 'GetTask'])
            self.assertEqual(self.calls[3]['params']['message']['role'], 'ROLE_USER')
            self.assertEqual(self.calls[4]['params']['id'], 'job-1')
            self.assertIn('job-1', self.output)

    def test_stop_before_send(self):
        for case, count in [('lines', 0), ('name', 1), ('open', 2), ('redirect', 3), ('error', 3)]:
            with self.subTest(case=case):
                self.assertNotEqual(self.invoke(case), 0)
                self.assertEqual(len(self.calls), count)

    def test_no_retry(self):
        for case in ('disconnect', 'rpc-id', 'reflection', 'state', 'echo'):
            with self.subTest(case=case):
                self.assertNotEqual(self.invoke(case), 0)
                self.assertEqual(sum(x.get('method') == 'SendMessage' for x in self.calls), 1)
                if case in ('state', 'echo'):
                    self.assertIn('job-1', self.output)
