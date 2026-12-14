import io
import json
from pathlib import Path
import runpy
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch


class Generate(unittest.TestCase):
    def invoke(self, *args, status=200, body=b'{"prompt_id":"synthetic-1"}'):
        script = Path(__file__).with_name('generate.py.example')
        output = io.StringIO()
        errors = io.StringIO()
        with patch('http.client.HTTPConnection') as connect, redirect_stdout(output), \
                redirect_stderr(errors), patch('sys.argv', [str(script), 'cup', *args]):
            response = connect.return_value.getresponse.return_value
            response.status = status
            response.read.return_value = body
            code = 0
            try:
                runpy.run_path(str(script), run_name='__main__')
            except SystemExit as exc:
                code = exc.code
        if connect.called:
            connect.assert_called_once()
            connect.return_value.request.assert_called_once()
            self.assertEqual(connect.return_value.request.call_args.args[:2], ('POST', '/prompt'))
        if code:
            self.assertEqual(output.getvalue(), '')
            self.assertNotIn('private-detail', errors.getvalue())
        return code, output.getvalue(), connect

    def test_forward(self):
        code, output, dry = self.invoke('--port', '18188')
        self.assertEqual(code, 0)
        dry.assert_not_called()
        self.assertEqual(json.loads(output)['prompt']['4']['inputs']['text'], 'cup')
        for port, flags in [(8188, []), (18188, ['--port', '18188'])]:
            code, result, connect = self.invoke('--submit', *flags)
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(result)['prompt_id'], 'synthetic-1')
            self.assertEqual(connect.call_args.args, ('127.0.0.1', port))
            self.assertEqual(connect.return_value.request.call_args.args[:3],
                             ('POST', '/prompt', output.rstrip()))

    def test_errors(self):
        for port in ['0', '65536']:
            code, _, connect = self.invoke('--submit', '--port', port)
            self.assertEqual(code, 2)
            connect.assert_not_called()
        self.assertEqual(self.invoke('--submit', status=503, body=b'private-detail')[0], 1)

    def test_invalid_submission_response(self):
        for body in (b'{}', b'{"prompt_id":""}', b'{"prompt_id":"  "}',
                     b'{"prompt_id":42}', b'[]', b'private-detail', b'\xff'):
            with self.subTest(body=body):
                code, _, connect = self.invoke('--submit', body=body)
                self.assertEqual(code, 1)
                connect.assert_called_once()
