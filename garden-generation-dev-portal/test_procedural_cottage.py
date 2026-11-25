"""Regression tests for parcel coverage and the seven-day acceptance check."""
import json
import unittest
from unittest.mock import patch
from pathlib import Path
from shapely import line_merge, union_all
from shapely.geometry import box, Polygon

from procedural_cottage import EDGE, OPEN_EDGES, PATH_RADIUS, TILE, choose_partition, planting_plan, prepare
from random import Random


class CottagePlans(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config=json.loads(Path(__file__).with_name('growth-plants.json').read_text())

    def test_lawn_uses_an_entire_connected_parcel(self):
        for seed in [0,2,8,11,1775242153,2598140180,4294967295]:
            layout,ground=planting_plan(self.config['layout'],seed)
            with self.subTest(seed=seed):
                self.assertEqual((layout,ground),planting_plan(self.config['layout'],seed))
                self.assertEqual(1,sum(u['species']=='lawn' for u in layout))
                lawn=Polygon(ground['lawn']['ring'])
                paving=union_all([Polygon(tri) for tri in ground['pavement']])
                remainder=box(-EDGE,-EDGE,EDGE,EDGE).difference(paving)
                parcels=remainder.geoms if remainder.geom_type=='MultiPolygon' else [remainder]
                self.assertTrue(any(lawn.symmetric_difference(p).area<1e-7 for p in parcels))

    def test_partitions_preserve_planting_space_and_continuous_lawns(self):
        counts={'edge':0,'loop':0}
        for seed in range(200):
            rng=Random(seed)
            entry=rng.uniform(-2.55,2.55)
            fx,fy=rng.uniform(-2.45,2.45),rng.uniform(2.55,3.55)
            routes,_,parcels,lawn=choose_partition(rng,seed,entry,fx,fy)
            kind=routes[2]
            counts[kind]+=1
            with self.subTest(seed=seed):
                for parcel in parcels:
                    self.assertGreaterEqual(parcel.area,3)
                    self.assertGreaterEqual(parcel.buffer(-.38).area,1.2)
                core=lawn.buffer(-PATH_RADIUS)
                self.assertEqual(core.geom_type,'Polygon')
                self.assertGreaterEqual(core.area,.35*lawn.area)
                if kind=='edge':
                    contact=line_merge(lawn.boundary.intersection(OPEN_EDGES))
                    longest=max(span.length for span in getattr(contact,'geoms',[contact]))
                    self.assertGreaterEqual(longest,2.2)
                else:
                    self.assertGreaterEqual(lawn.area,.20*TILE.area)
                    self.assertEqual(lawn.boundary.intersection(OPEN_EDGES).length,0)
        self.assertGreater(counts['edge'],counts['loop'])
        self.assertGreater(min(counts.values()),0)

    def test_rejected_candidates_still_produce_a_lawn(self):
        units=self.config['layout']
        def reject_first_sites(rng, seed, entry, fx, fy, units):
            if seed==0:
                return choose_partition(rng, seed, entry, fx, fy, units)
            return None

        with patch('procedural_cottage.choose_partition',side_effect=reject_first_sites):
            layout,ground=planting_plan(units,83)
        self.assertGreater(ground['lawn']['area'],0)
        self.assertEqual(1,sum(u['species']=='lawn' for u in layout))
        self.assertEqual(83,ground['seed'])

    def test_baseline_for_each_gallery_plan(self):
        for seed in [0,4,6,7,8,9,10]+json.loads(Path(__file__).with_name('gallery-seeds.json').read_text()):
            with self.subTest(seed=seed):
                config=prepare(self.config,seed,42)
                self.assertEqual(1,sum(unit['species']=='lawn' for unit in config['layout']))
                present={unit['species'] for unit in config['layout']}
                for group in [{'yew','goldcrest'},{'climber','jasmine'}]:
                    self.assertEqual(len(present & group),1)
                for group in [{'salvia','sage'},{'geranium','vinca'},{'nepeta','ajuga','lambsear'},
                              {'delphinium','lupin'},{'rose','peony'},{'mock','lilac'}]:
                    self.assertLessEqual(len(present & group),1)
                self.assertLess(len(present),len(config['plants']))
                ground=config['groundPlan']
                self.assertGreaterEqual(ground['bedCore'],.10)
                self.assertGreaterEqual(ground['mainBedCore'],.075)
                paving=union_all([Polygon(tri) for tri in ground['pavement']])
                self.assertTrue(TILE.covers(paving))
                self.assertAlmostEqual(paving.area,ground['pavedArea'])
                check=config['completionCheck']
                self.assertEqual(list(range(8)),[d['day'] for d in check['days']])
                self.assertEqual(check['days'][-1]['mature'],len(config['layout']))
                self.assertNotEqual(config.get('individualVariation'),False)


if __name__=='__main__':
    unittest.main()
