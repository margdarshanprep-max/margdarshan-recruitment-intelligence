import unittest
from monitor import candidates
class MonitorTest(unittest.TestCase):
    def test_dedup(self):
        self.assertEqual(len(candidates('<a href="/a.pdf">Notice</a>'*2,'https://example.org')),1)
    def test_unsafe(self):
        self.assertEqual(candidates('<a href="javascript:alert(1)">Apply</a>','https://example.org'),[])
    def test_relative(self):
        self.assertEqual(candidates('<a href="/result">Result</a>','https://example.org')[0]['url'],'https://example.org/result')
