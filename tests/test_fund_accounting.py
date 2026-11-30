from pathlib import Path
import unittest
from tempfile import TemporaryDirectory
from yield_share_anatomy.fund_accounting import read_csv,convert,reconcile,half2,run,DEFAULT_DATA,anchor_returns

class AccountingTest(unittest.TestCase):
    def setUp(self):
        self.rows={r['period']:convert(r) for r in read_csv(DEFAULT_DATA/'ytsl_statement_inputs.csv')}
    def test_all_periods_reconcile(self):
        for row in self.rows.values():reconcile(row)
    def test_failure(self):
        row={**self.rows['FY2025'],'options_realized':0}
        with self.assertRaises(ValueError):reconcile(row)
    def test_half_year_flows(self):
        row=half2(self.rows['FY2025'],self.rows['FY2025H1'])
        self.assertEqual(row['opening_nav'],171328784)
        self.assertIsNone(row['weighted_average_units'])
        self.assertEqual(reconcile(row)['options_pnl'],35721005)
    def test_full_run(self):
        with TemporaryDirectory() as d:
            a=run(out=Path(d)); self.assertEqual(a['annual_totals']['options_pnl'],63207016)
            self.assertEqual(a['annual_totals']['operations'],214045087)
            self.assertEqual(a['position_snapshot']['contracts'],2846)
    def test_fiscal_returns(self):
        a=anchor_returns(read_csv(DEFAULT_DATA/'fiscal_return_anchors.csv'))
        self.assertAlmostEqual(a[2]['ytsl_nav_drip_pct'],84.7963850621076,places=8)
        self.assertAlmostEqual(a[2]['tsla_cad_pct'],84.07301608418764,places=8)

if __name__=='__main__':unittest.main()
