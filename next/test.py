import unittest
import subprocess as sp
import pathlib
import tempfile
import hashlib

P = pathlib.Path


class Lab(unittest.TestCase):
    def test_meta(self):
        with tempfile.TemporaryDirectory() as t:

            def build(i):
                out = P(t) / i
                sp.run(["/usr/bin/python3", "build.py", str(out)], check=True)
                return {
                    p.stem: (
                        hashlib.sha256(p.read_bytes()).hexdigest(),
                        sp.check_output(["dpkg-deb", "-f", p, "Depends"], text=True),
                    )
                    for p in out.glob("*.deb")
                }

            a = build("one")
            self.assertEqual(a, build("two"))
            self.assertEqual(len(a), 4)
            self.assertIn("mi-linux-core", a["mi-linux-server"][1])
            self.assertNotRegex(a["mi-linux-server"][1], "gnome|cockpit|ssh|docker")
            self.assertIn("mi-linux-gnome", a["mi-linux-desktop"][1])
            self.assertIn("unattended-upgrades", a["mi-linux-core"][1])


if __name__ == "__main__":
    unittest.main()
