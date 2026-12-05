import unittest
import pandas as pd
from engine import sample_data,run,validate,optimize
class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.df=sample_data(); cls.r=run(cls.df)
    def test_horizon(self):
        self.assertEqual(len(self.r['rows']),30)
        self.assertEqual(self.r['rows'][0]['date'],'2026-12-07')
    def test_capacity_bounds(self):
        for r in self.r['rows']:
            self.assertTrue(0<=r['rooms']<=100)
            self.assertTrue(2800<=r['rate']<=5200)
            self.assertAlmostEqual(r['rooms']+r['available'],100)
    def test_static_comparison(self):
        for r in self.r['rows']: self.assertGreaterEqual(r['revenue']+1e-6,r['static_revenue'])
    def test_dynamic_response(self):
        lo=optimize(35,100,4000,.65,2800,5200); hi=optimize(90,100,4000,.65,2800,5200)
        self.assertLess(lo[0],4000); self.assertGreater(hi[0],4000)
    def test_zero_and_fixed_price(self):
        self.assertEqual(optimize(65,100,4000,.65,4000,4000),(4000.,65.,260000.))
        self.assertEqual(optimize(0,100,4000,.65,4000,4000),(4000.,0.,0.))
    def test_kpis(self):
        m=self.r['metrics']; self.assertAlmostEqual(m['revpar'],m['revenue']/3000)
        self.assertAlmostEqual(m['adr']*m['occupancy']/100,m['revpar'])
    def test_invalid_upload(self):
        d=self.df.copy();d.loc[0,'rooms_sold']=101
        with self.assertRaises(ValueError):validate(d)
        with self.assertRaises(ValueError):validate(self.df.iloc[1:30])
        with self.assertRaises(ValueError):validate(pd.concat([self.df,self.df.iloc[:1]]))
        with self.assertRaises(ValueError):validate(self.df.drop(index=5))
    def test_invalid_settings(self):
        with self.assertRaises(ValueError):run(self.df,{'min_rate':5000})
        with self.assertRaises(ValueError):run(self.df,{'events':'2020-01-01'})
    def test_events(self):
        r=run(self.df,{'events':'2026-12-25'}); day=next(x for x in r['rows'] if x['date']=='2026-12-25'); self.assertTrue(day['event']);self.assertIn('Event scenario',day['reason'])
    def test_holdout(self):
        self.assertEqual(len(self.r['holdout']),30);self.assertGreaterEqual(self.r['metrics']['mae'],0)
    def test_deterministic(self):self.assertEqual(self.r,run(self.df))
if __name__=='__main__':unittest.main()
