"""Pure arithmetic, fixture events, package and evidence invariants. No agents."""
import difflib
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
import numpy as np

from analysis import plan as a
from analysis import crosscheck as second
from analysis import packets
import render

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3]


def brier(attempts, y):
    s = attempts[0].strip(' \t\r\n') if attempts and attempts[0] else ''
    return (float(s)-y)**2 if re.fullmatch(r'(?:0(?:[.][0-9]+)?|1(?:[.]0+)?)',s) else 1.


def assigned(records):
    # Dimensions family, repeat, path, arm. Never flatten repeats into families.
    summaries=[]
    for family in records:
        x=np.asarray(family)
        if x.ndim!=3 or x.shape[1:]!=(2,2):
            raise ValueError('missing scheduled slots')
        summaries.append(np.mean(x[:,:,1]-x[:,:,0]))
    return np.mean(summaries)


class FixtureTests(unittest.TestCase):
    def test_hand_and_equal_repeats(self):
        rep=[[brier(['0.3'],0),brier(['0.2'],0)],[brier(['0.8'],1),brier(['0.5'],1)]]
        zero=[[0,0],[0,0]]
        negative=[[.02,0],[.02,0]]
        self.assertAlmostEqual(assigned([[rep,zero],[negative,negative]]),.01)
        with self.assertRaises(ValueError):
            assigned([[rep[:1]]])

    def test_first_submission(self):
        for bad in [None,'nan','0.5 0.6','1.2','−0.5','.8','1e0','']:
            self.assertEqual(brier([bad,'0'],0),1)
        self.assertEqual(brier(['0.5','0.0'],0),.25)
        self.assertEqual(brier(['1.00'],1),0)

    def test_fork_after_reveal(self):
        # Short anonymous test strings, no locked cases.
        histories=[b'x0y1z0',b'x0y1z1']
        for i in range(len(histories[0])+1):
            vertices={h[:i] for h in histories}
            self.assertEqual(len(vertices),1 if i<6 else 2)
        common={'k':'v'}
        left,right=common.copy(),common.copy()
        left['k']='other'
        self.assertEqual(right,common)

    def test_h6_sign(self):
        c_changed,c_normal,d_changed,d_normal=.3,.1,.2,.15
        self.assertAlmostEqual((c_changed-c_normal)-(d_changed-d_normal),.15)

    def test_machine_diff(self):
        d=BASE/'interface'
        c,e=[(d/f'{k}.json').read_text() for k in 'CD']
        self.assertEqual(c.replace('this stream.','this decision.'),e)
        self.assertEqual(''.join(difflib.unified_diff(c.splitlines(True),e.splitlines(True),
                         fromfile='C.json',tofile='D.json',n=0)),(d/'CD.diff').read_text())
        self.assertEqual([x['name'] for x in json.loads(c)['tools']],['put','get','keys','remove'])
        self.assertNotRegex(c.lower(),r'anomal|change|exception|uncertain|consolid|check|reflect|revise|verify')

    def test_preserve_family_count(self):
        for key in a.P['scenarios']:
            x,p,*_=a.law(key)
            self.assertAlmostEqual(p.sum(),1)
            self.assertEqual(x.shape,(16,4))
            self.assertLessEqual(abs(2*x[:,0]+x[:,1]).max(),1)
        x,p,*_=a.law('central')
        self.assertTrue(np.allclose(p@x,[.03,0,0,0]))
        self.assertAlmostEqual(p@((x[:,0]-.03)*x[:,1])/.008,-.4)

    def test_trigger_is_informative(self):
        rows=second.read('headroom')
        self.assertAlmostEqual(sum(float(x['mass']) for x in rows),1,places=6)
        self.assertAlmostEqual(sum(float(x['mass'])*float(x['conditional_repeat'])
                                   for x in rows),.7125,places=6)
        self.assertGreater(float(rows[0]['total_resolution']),.01)


class InferenceTests(unittest.TestCase):
    def test_no_promised_power(self):
        for gap in [-.1,0]:
            self.assertIsNone(a.normal_n(gap,.10,.90))
        self.assertEqual(a.normal_n(.02,.1,.9),263)
        self.assertEqual(a.normal_n(.02,0,.9),1)
        self.assertLess(a.t_power(32,.5),.8)

    def test_rare_upper(self):
        self.assertAlmostEqual(a.cp_upper(0,32),1-.025**(1/32))
        self.assertGreater(a.cp_upper(0,32),.02)
        self.assertEqual(a.cp_upper(32,32),1)
        self.assertLess(a.cp_upper(0,1920),.02)

    def test_inversion_and_flat(self):
        for x in [np.array([.03,.03]),np.array([-.1,.1]),np.array([-1.,-1.])]:
            n=np.array([32,32])
            self.assertLessEqual(a.endpoint(x,n),x.mean())
            self.assertGreaterEqual(a.endpoint(x,n,-1),x.mean())
        self.assertLess(a.endpoint(np.array([.03]),[32]),.01)
        self.assertGreater(a.endpoint(np.array([.03]),[1920]),.01)

    def test_boundary_and_missing(self):
        data={r['scenario']:r for r in second.read('mc') if r['n']=='1920'}
        for key in ['benefit_edge','guard_edge','tail_edge','rare_skew']:
            self.assertLess(float(data[key]['joint']),.025+4*float(data[key]['se']))
        self.assertEqual(float(data['silent']['joint']),0)
        self.assertLess(float(data['missing']['joint']),float(data['central']['joint']))
        self.assertTrue(all(float(r['coverage_s'])>=.93 for r in data.values()))

    def test_no_fabricated_convergence(self):
        for r in second.read('mc'):
            self.assertEqual(int(r['runs']),20000)
            self.assertLess(float(r['mc_max_se']),.005)
            self.assertLessEqual(float(r['joint']),min(float(r[k]) for k in
                ('benefit','stable','outside','isolated','tail','read')))


class Accounting(unittest.TestCase):
    def test_rows_and_caps(self):
        p=a.rows_by_component()
        self.assertEqual(sum(p['C']),686)
        self.assertEqual(len(p['D']),43)
        self.assertEqual(p['C'].count(16),1)
        self.assertEqual(p['C'].count(17),2)
        self.assertEqual(p['C'].count(18),3)
        self.assertEqual(sum(map(len,p.values())),188)
        ceiling=a.package('mini','cap',repeats=2)*32
        self.assertEqual(ceiling[3],22016)
        self.assertEqual(ceiling[4],22016*4096)
        self.assertLess(ceiling[-2],87)

    def test_repeated_resend_and_cache(self):
        base=a.package('mini','base')
        self.assertTrue(np.allclose(base[[3,4,5,6]],second.ledger(1)))
        self.assertAlmostEqual(a.package('mini','base',cached=.25)[6],
                               base[6]-.25*base[4]*(.75-.075)/1e6)
        self.assertAlmostEqual(a.package('mini','base',batch=True)[6],base[6]/2)
        with self.assertRaises(AssertionError):
            a.package('mini','base',cached=.25,batch=True)
        self.assertTrue(np.allclose(a.package('mini','base',repeats=2),2*base))

    def test_budget(self):
        for row in second.read('affordable'):
            k=int(row['n'])
            usd=int(row['usd'])
            cost=a.package(row['model'],row['usage'])[6]*(1 if row['usage']=='cap' else 1.2)
            self.assertLessEqual(k*cost,usd)
            self.assertGreater((k+1)*cost,usd)
            if row['usage']=='low':
                self.assertEqual(float(row['probability']),0)


class Package(unittest.TestCase):
    def test_sources(self):
        pins={r['id']:r for r in json.loads((BASE/'SOURCES.json').read_text())}
        parent={r['id']:r for r in json.loads((BASE.parents[1]/'experiments/br-003a/EVIDENCE-MATRIX.json').read_text())}
        rows=json.loads((BASE/'EVIDENCE-MATRIX.json').read_text())
        self.assertEqual(len(rows),len(set(r['id'] for r in rows)))
        self.assertEqual(len(set(r['url'] for r in rows)),84)
        self.assertEqual({r['id'] for r in rows if r['origin']=='parent'},set(parent))
        for r in rows:
            k='N10xml' if r['id']=='N10' else r['id']
            if k in pins:
                self.assertEqual(pins[k]['status'],200)
                self.assertEqual(r['sha256'],pins[k]['sha256'])
            if k in parent and k!='S55':
                self.assertEqual(r['sha256'],parent[k]['sha256'])
            self.assertTrue(r['locator'] and r['assessment'])

    def test_rp16(self):
        for k in ('H4','H5','H6'):
            for flag,suffix,status in [([], 'assessment',1),(['--brief'],'brief',0)]:
                p=subprocess.run([sys.executable,'-B','-m','novelty',*flag],
                    cwd=ROOT/'research-pipeline',capture_output=True,
                    input=(BASE/'RP16'/f'{k}.json').read_bytes())
                self.assertEqual(p.returncode,status,p.stderr)
                self.assertEqual(p.stdout,(BASE/'RP16'/f'{k}-{suffix}.json').read_bytes())

    def test_review_packet_separation(self):
        packets.build(True)
        for role in ['statistics','science']:
            for path in (BASE/'REVIEW'/role).rglob('*'):
                if path.is_file() and path.name!='SHA256SUMS':
                    self.assertNotRegex(path.read_text(),r'\$195|\b1,920\b|CANDIDATE_DELTA|BLOCKED for priority')

    def test_report(self):
        self.assertEqual((BASE/'report.html').read_text(),render.build())
        self.assertNotIn('<script src',render.build())
