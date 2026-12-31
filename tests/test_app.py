import os, sys, tempfile, unittest
from unittest.mock import patch
os.environ.update(DB_PATH=tempfile.mktemp(), DEMO_LLM_DELAY='0', DEMO_FAILURE_RATE='0', OPENROUTER_API_KEY='')
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import app as A

class Flow(unittest.TestCase):
    def test_flow(self):
        with patch.object(A.requests, 'post') as net:
            for _ in range(40): A.step()
            self.assertEqual(A.run_batch(), 5)
            self.assertGreater(A.run_batch(True), 0)
            net.assert_not_called()
        self.assertFalse(A.q("SELECT 1 FROM logs WHERE pred='Normal' AND state!='NORMAL'"))
        c = A.app.test_client()
        i = c.get('/api/dashboard').json['resolved'][0]['id']
        url = f'/api/errors/{i}/remediate'
        self.assertEqual(c.post(url, json={}).status_code, 403)
        self.assertEqual(c.post(url, json={'approved':True}).status_code, 200)
        self.assertEqual(c.post(url, json={'approved':True}).status_code, 409)
        self.assertEqual(c.post('/api/mode', json={'mode':'live'}).status_code, 400)
    def test_failed_request_keeps_errors(self):
        A.put('mode','live')
        for _ in range(10): A.step()
        with patch.object(A.requests, 'post', side_effect=A.requests.Timeout):
            n = A.run_batch(True)
        self.assertEqual(len(A.q("SELECT 1 FROM logs WHERE mode='live' AND state='UNRESOLVED'")), n)
        A.put('mode','demo')
unittest.main()
