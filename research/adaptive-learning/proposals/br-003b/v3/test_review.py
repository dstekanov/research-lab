import csv,difflib,hashlib,json,math,unittest
import numpy as np
from common import BASE,read
from power import support
from statistics_check import tails,cut,exact
from costing import ledger,bridge
class Review(unittest.TestCase):
    def test_isolation(self):
        ids=[]
        for role in [BASE/'R1',BASE/'R2',BASE/'R3',BASE.parent/'h5-review']:
            data=(role/'INPUT.sha256').read_text()
            self.assertNotRegex(data,'report|tests|html|POWER|tables/')
            ids.append(hashlib.sha256(data.encode()).hexdigest())
        self.assertEqual(len(set(ids)),4)
    def test_prompts(self):
        a,b=[(BASE/'interface'/(x+'.json')).read_text() for x in 'CD']
        self.assertEqual(a.replace('this stream','this decision'),b)
        patch=''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),'C.json','D.json',n=0))
        self.assertEqual((BASE/'interface/CD.diff').read_text(),patch)
        self.assertFalse(json.loads(a)['parallel_tool_calls'])
    def test_prefix(self):
        # Tiny synthetic prefix labels only. No evaluation instances or inference.
        from copy import deepcopy
        prefix=dict.fromkeys(('I','P','S'),'same')
        store={'same':{'x':'a'}}
        def fork(prefix,outcome,store):
            calls={p:deepcopy(store[p]) for p in set(prefix.values())}
            child={k:p+outcome[k] for k,p in prefix.items()}
            return child,{child[k]:deepcopy(calls[p]) for k,p in prefix.items()}
        a,s=fork(prefix,dict(I='a',P='a',S='b'),store)
        self.assertEqual(len(s),2)
        b,t=fork(a,dict(I='a',P='b',S='a'),s)
        self.assertEqual(len(t),3)
        t[b['I']]['x']='c'
        self.assertEqual(t[b['P']]['x'],'a')
        self.assertEqual(s[a['P']]['x'],'a')
        self.assertEqual(17+len(s)+8*len(t),43)
    def test_hidden(self):
        full={int(x['t']):float(x['risk']) for x in read('rules') if x['stratum']=='all' and x['rule']=='full'}
        with (BASE/'R3/first/suffix.csv').open() as f:
            for row in csv.DictReader(f):
                if int(row['row']) in full and int(row['last_rows'])+1==int(row['row']):
                    self.assertAlmostEqual(full[int(row['row'])],float(row['brier']),10)
        self.assertAlmostEqual(full[19],.177509950193,10)
    def test_policy(self):
        for u in [0,.001,.75,1]:
            for w in [-.25,0,.5,1]:
                p,x,s,ld,lc,use,y=support(w,u)
                self.assertAlmostEqual(p@x,u*(2*w-w*w)*.02733379980746,11)
                self.assertTrue(np.allclose(x,ld-lc))
                self.assertTrue(np.all(x[use==0]==0))
    def test_discrete(self):
        self.assertEqual([tails(i) for i in (182,183,1920)],[-1,0,26])
        self.assertTrue(0<exact(204)[-1]<.00002)
        self.assertEqual(cut(1920,4,0,.08,-.01),978)
    def test_missing(self):
        m=read('missing')
        self.assertAlmostEqual(sum(float(x['mass']) for x in m),1,11)
        self.assertAlmostEqual(sum(float(x['contribution']) for x in m),.22515797161,9)
        for r in m:
            self.assertAlmostEqual(sum(float(x) for k,x in r.items() if k.startswith('fail') or k=='pass'),1,8)
    def test_veto(self):
        self.assertAlmostEqual(.41-(.175+.45)/2,.0975)
        self.assertLess(2*.0975-.235,0)
        for row in read('policies'):
            if row['scenario'] in ['silent','stable_harm','saturated','null']:
                self.assertEqual(float(row['pass_rate']),0)
        self.assertEqual(bridge(1920),(.98925,.98925))
    def test_price(self):
        with (BASE.parent/'tables/costs.csv').open() as f:
            v2={(r['package'],r['usage']):r for r in csv.DictReader(f) if r['model']=='mini'}
        for r in read('price'):
            ref=v2['pilot' if r['n']=='32' else 'dual90' if r['package']=='core' else 'expanded',r['style']]
            for k in ['usd','input','output','requests','hours']:
                self.assertAlmostEqual(float(r[k]),float(ref[k]),5)
    def test_challenge(self):
        h=BASE.parent/'h5-review'
        data=json.loads((h/'matrix.json').read_text())
        self.assertEqual(len(data),92)
        self.assertTrue(all(len(x['features'])==11 for x in data))
        self.assertEqual(sum(x['review']=='passages' for x in data),16)
        self.assertEqual(json.loads((h/'rp16-result.json').read_text())['second'],'BLOCKED')
    def test_reconciliation(self):
        self.assertEqual(len(read('reconciliation')),362)
        self.assertTrue(all(x=='1' for r in read('reconciliation') for k,x in r.items() if k.endswith('_reference')))
