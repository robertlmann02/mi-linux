import unittest
from datetime import datetime, timezone
import advisory as a


class Security(unittest.TestCase):
    def test_release(self):
        data = {'forky': {'status': 'resolved', 'fixed_version': '0'},
                'trixie': {'status': 'resolved', 'fixed_version': '1:1.0-1+deb13u2'}}
        for ed in ('desktop', 'server', 'core'):
            self.assertEqual(a.verdict(ed, '1:1.0-1+deb13u1', data), 'candidate')
            self.assertEqual(a.verdict(ed, '1:1.0-1+deb13u2', data), 'fixed-version')
        self.assertEqual(a.verdict('founder', '1', data), 'not-affected')
        self.assertEqual(a.verdict('mann', '1', data), 'unknown')

    def test_coverage(self):
        self.assertEqual(a.verdict('desktop', '1', {'forky': {'fixed_version': '0'}}), 'unknown')
        self.assertEqual(a.verdict('server', '1', {}), 'unknown')
        self.assertEqual(a.verdict('core', '1', {'trixie': {'status': 'resolved'}}), 'unknown')
        self.assertEqual(a.review({}, {}, set())['unknown'], sorted(a.SUITES))

    def test_metadata(self):
        now = datetime(2027, 1, 1, tzinfo=timezone.utc)
        self.assertEqual(a.expiry('', now), 'unknown')
        self.assertEqual(a.expiry('Valid-Until: Thu, 31 Dec 2026 18:00:00 UTC', now), 'expired')
        self.assertEqual(a.expiry('Valid-Until: Sat, 02 Jan 2027 18:00:00 UTC', now), 'current')
