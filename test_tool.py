# Created and owned by Shoukhin.
import unittest
from tool import audit
def full(i="f",t=0,ds="a",ok=True):return dict(id=i,dataset=ds,captured_at=t,kind="full",parent=None,verified=ok)
def inc(i="i",p="f",t=1,ds="a",ok=True):return dict(id=i,dataset=ds,captured_at=t,kind="incremental",parent=p,verified=ok)
def run(*r,target="i"):return audit(dict(backups=list(r),targets=[target]))["targets"][0]
class Tests(unittest.TestCase):
    def test_chain(self):self.assertEqual(run(full(),inc(),inc("j","i",2),target="j")["chain"],["f","i","j"])
    def test_missing(self):self.assertEqual(run(inc())["blocker"],"missing_record")
    def test_unverified(self):self.assertEqual(run(full(ok=False),inc())["blocker"],"unverified_record")
    def test_dataset(self):self.assertEqual(run(full(ds="b"),inc())["blocker"],"dataset_mismatch")
    def test_chronology(self):self.assertEqual(run(full(t=1),inc())["blocker"],"invalid_chronology")
    def test_cycle(self):self.assertEqual(run(inc("i","i"))["blocker"],"cycle")
    def test_full(self):self.assertTrue(run(full(),target="f")["passed"])
    def test_invalid(self):
        for records in ([full(),full()],[inc(t=True)],[full(ok=1)],[inc(p=None)]):
            with self.assertRaises(ValueError):run(*records)
