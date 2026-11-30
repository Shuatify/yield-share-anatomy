from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from yield_share_anatomy.fund_accounting_2026 import run
class InterimTest(TestCase):
    def test_reconciliation(self):
        with TemporaryDirectory() as d:
            r=run(out=Path(d));self.assertEqual(r['period']['operations'],-58277353);self.assertEqual(r['period']['options_pnl'],35731955);self.assertEqual(r['cumulative']['options_pnl'],98938971);self.assertEqual(r['cumulative']['operations'],155767734)
    def test_positions(self):
        with TemporaryDirectory() as d:
            r=run(out=Path(d));self.assertEqual(r['position']['contracts'],3632);self.assertAlmostEqual(r['position']['nominal_coverage'],.390304710629678);self.assertEqual(r['distribution_bridge']['naive_accrual_to_cash_residual'],8100000)
