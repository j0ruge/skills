"""Regressões do transporte JSONL, independentes do cliente instalado."""

import json
import sys
import unittest
from unittest import mock

import test_codex_distribution as distribution


class ProtocolTests(unittest.TestCase):
    def sandbox(self, *args):
        """Emula um servidor que responde em lote e mantém o pipe aberto."""
        messages = [dict(id=1, result={}), dict(id=2, result=dict(data=[
            dict(errors=[], skills=[dict(name='example:skill', pluginId='example@test')])]))]
        script = ('import os, sys, time\n'
                  'for _ in range(3): sys.stdin.readline()\n'
                  f'chunks = {self.chunks(messages)!r}\n'
                  'for chunk in chunks:\n'
                  '    os.write(1, chunk)\n'
                  '    if len(chunks) > 1: time.sleep(.002)\n'
                  'sys.stdin.read()\n')
        return [sys.executable, '-c', script]

    def chunks(self, messages):
        """Entrega initialize e skills/list no mesmo write do servidor."""
        return [('\n'.join(map(json.dumps, messages)) + '\n').encode()]

    def test_burst_responses_are_read_without_waiting_for_more_bytes(self):
        """A segunda linha pronta não depende de uma terceira escrita no pipe."""
        self.assertEqual(distribution.DistributionTests.discovered_skills(self), ['example:skill'])

    def test_eof_before_response_has_explicit_diagnostic(self):
        """EOF após initialize informa a falta de skills/list sem travar."""
        with mock.patch.object(self, 'sandbox', return_value=[sys.executable, '-c',
                               'import sys; [sys.stdin.readline() for _ in range(3)]; print(\'{"id":1}\')']):
            with self.assertRaisesRegex(AssertionError, 'skills/list não respondeu'):
                distribution.DistributionTests.discovered_skills(self)

    def test_fragmented_json_lines_are_reassembled(self):
        """Um JSONL dividido entre várias leituras mantém todos os bytes."""
        original = self.chunks

        def fragments(messages):
            payload, = original(messages)
            return [payload[i:i+3] for i in range(0, len(payload), 3)]

        with mock.patch.object(self, 'chunks', side_effect=fragments):
            self.assertEqual(distribution.DistributionTests.discovered_skills(self), ['example:skill'])


if __name__ == '__main__':
    unittest.main()
