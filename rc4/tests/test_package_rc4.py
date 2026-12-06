"""Offline safety and inventory checks for the archive builder."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile, ZipInfo
from package_rc4 import audit, inspect_members, parse_manifest, safe_name, ROOT_NAME

class RC4Package(unittest.TestCase):
    def test_rejects_local_and_nonportable_paths(self):
        for name in ("../escape","/tmp/source","a/../../host","foo/.env.local",
                     "local/__pycache__/module.pyc","A/CON.py","a\\b"):
            with self.subTest(path=name),self.assertRaises(ValueError):
                safe_name(name)

    def test_manifest_rejects_case_collisions(self):
        row="0"*64+"  "
        with self.assertRaisesRegex(ValueError,"duplicate"):
            parse_manifest((row+"Doc.md\n"+row+"doc.md\n").encode())

    def test_member_checks_reject_symlink_and_duplicate_case(self):
        for kind in ("symlink","case"):
            b=BytesIO()
            with ZipFile(b,"w") as z:
                if kind=="symlink":
                    i=ZipInfo("source/thing")
                    i.create_system=3
                    i.external_attr=(stat.S_IFLNK|0o777)<<16
                    z.writestr(i,"relative")
                else:
                    z.writestr("source/A.txt","a")
                    z.writestr("source/a.txt","b")
            with ZipFile(b) as z,self.assertRaises(ValueError):
                inspect_members(z)

    def test_archive_exact_membership_and_baseline(self):
        payload=b"unchanged inherited file\n"
        digest=sha256(payload).hexdigest()
        baseline=f"{digest}  source.txt\n".encode()
        manifest=(f"{sha256(baseline).hexdigest()}  RC3_SHA256\n"
                  f"{digest}  source.txt\n").encode()
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"candidate.zip"
            with ZipFile(p,"w") as z:
                for name,data in (("RC4_SHA256",manifest),("RC3_SHA256",baseline),("source.txt",payload)):
                    z.writestr(f"{ROOT_NAME}/{name}",data)
            self.assertEqual(audit(p)["inherited_rc3_entries"],1)
            with ZipFile(p,"a") as z:z.writestr(f"{ROOT_NAME}/unlisted.txt","extra")
            with self.assertRaisesRegex(ValueError,"exactly match"):audit(p)
