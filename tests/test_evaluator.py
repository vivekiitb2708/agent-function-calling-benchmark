import unittest
import json
from pathlib import Path
from generate_dataset import build
from evaluator import evaluate, score_case, demo_responses
from tools import execute, tool_specs

class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.cases=build()
        self.case=self.cases[0]
        self.good={'calls':self.case['expected_calls'],'answer':self.case['expected_answer']}
    def test_dataset_size(self):
        self.assertEqual(len(self.cases),60)
        self.assertEqual(len({c['id'] for c in self.cases}),60)
    def test_dataset_reproducibility(self):
        self.assertEqual(self.cases,json.loads((Path(__file__).resolve().parents[1]/'data/benchmark.json').read_text()))
    def test_reference_execution(self):
        for c in self.cases:
            if c['expected_calls']:
                outputs=[execute(t['name'],t['arguments']) for t in c['expected_calls']]
                self.assertEqual(outputs[-1],c['expected_answer'])
    def test_correct_trace(self):
        self.assertTrue(score_case(self.case,self.good)['passed'])
    def test_wrong_argument(self):
        r=score_case(self.case,{'calls':[{'name':'add','arguments':{'a':9,'b':1}}],'answer':self.case['expected_answer']})
        self.assertTrue(r['tool_sequence']); self.assertFalse(r['arguments']); self.assertFalse(r['passed'])
    def test_wrong_tool(self):
        self.assertFalse(score_case(self.case,{'calls':[{'name':'multiply','arguments':{'a':-3,'b':1}}],'answer':-2})['tool_sequence'])
    def test_wrong_answer(self):
        self.assertFalse(score_case(self.case,{**self.good,'answer':999})['passed'])
    def test_missing_response(self):
        self.assertFalse(score_case(self.case,None)['passed'])
    def test_malformed_trace(self):
        self.assertFalse(score_case(self.case,{'calls':[42],'answer':-2})['execution'])
    def test_boolean_rejected(self):
        with self.assertRaises(ValueError): execute('add',{'a':True,'b':1})
    def test_extra_argument_rejected(self):
        with self.assertRaises(ValueError): execute('add',{'a':2,'b':1,'c':3})
    def test_invalid_domain(self):
        for name,args in [('shipping_quote',{'quantity':-1,'zone':'local'}),('inventory_lookup',{'sku':'X'}),('add_days',{'start':'bad','days':1}),('convert_length',{'meters':1,'unit':'kg'})]:
            with self.subTest(name=name), self.assertRaises(ValueError): execute(name,args)
    def test_workflow_order(self):
        c=next(c for c in self.cases if len(c['expected_calls'])==2)
        self.assertFalse(score_case(c,{'calls':list(reversed(c['expected_calls'])),'answer':c['expected_answer']})['passed'])
    def test_no_tool(self):
        c=next(c for c in self.cases if c['category']=='no_tool')
        self.assertTrue(score_case(c,{'calls':[],'answer':c['expected_answer']})['passed'])
        self.assertFalse(score_case(c,{'calls':[{'name':'add','arguments':{'a':1,'b':2}}],'answer':c['expected_answer']})['passed'])
    def test_demo_metrics(self):
        r=evaluate(self.cases,demo_responses(self.cases))
        self.assertEqual(r['overall']['passed'],.95)
        self.assertEqual(sum(not c['passed'] for c in r['cases']),3)
    def test_unknown_id(self):
        with self.assertRaises(ValueError): evaluate(self.cases,{'unknown':{}})
    def test_schema(self):
        self.assertEqual(len(tool_specs()),6)
        self.assertFalse(tool_specs()[0]['parameters']['additionalProperties'])

if __name__=='__main__': unittest.main()
