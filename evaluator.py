"""Score recorded traces, not live model behavior."""
import argparse
import json
from pathlib import Path
from collections import defaultdict
from tools import execute, tool_specs

ROOT=Path(__file__).parent

def strict_equal(a,b):
    # JSON serialization distinguishes true, 1, and 1.0; keys sorted.
    return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)

def score_case(case, response):
    expected=case['expected_calls']
    calls=response.get('calls') if isinstance(response,dict) else None
    if not isinstance(calls,list):
        return {'tool_sequence':False,'arguments':False,'execution':False,'answer':False,'passed':False,'errors':['missing or invalid calls array']}
    well_formed=all(isinstance(c,dict) and set(c)=={'name','arguments'} and isinstance(c['name'],str) and isinstance(c['arguments'],dict) for c in calls)
    sequence=well_formed and [c['name'] for c in calls]==[c['name'] for c in expected]
    arguments=sequence and all(strict_equal(c['arguments'],e['arguments']) for c,e in zip(calls,expected))
    errors=[]; outputs=[]
    if not sequence: errors.append('incorrect tool sequence')
    if not arguments: errors.append('incorrect arguments')
    execution=well_formed
    if well_formed:
        for c in calls:
            try: outputs.append(execute(c['name'],c['arguments']))
            except ValueError as exc:
                execution=False; errors.append(str(exc)); break
    else: errors.append('malformed tool call')
    answer='answer' in response and strict_equal(response['answer'],case['expected_answer'])
    if not answer: errors.append('incorrect or missing final answer')
    return {'tool_sequence':sequence,'arguments':arguments,'execution':execution,'answer':answer,
            'passed':sequence and arguments and execution and answer,'errors':errors,'tool_outputs':outputs}

def evaluate(cases,responses):
    known={c['id'] for c in cases}
    if len(known)!=len(cases): raise ValueError('duplicate dataset ID')
    if not isinstance(responses,dict): raise ValueError('responses must be an object keyed by case ID')
    unknown=set(responses)-known
    if unknown: raise ValueError(f'unknown response IDs: {sorted(unknown)}')
    results=[]; categories=defaultdict(list)
    for case in cases:
        result=score_case(case,responses.get(case['id']))
        result.update(id=case['id'],category=case['category'])
        results.append(result); categories[case['category']].append(result)
    def summary(rows):
        n=len(rows)
        return {'count':n,**{k:round(sum(r[k] for r in rows)/n,4) if n else 0 for k in ('tool_sequence','arguments','execution','answer','passed')}}
    return {'overall':summary(results),'by_category':{k:summary(v) for k,v in sorted(categories.items())},'cases':results}

def demo_responses(cases):
    # Oracle-derived synthetic traces; not a model. Inject three known errors.
    responses={c['id']:{'calls':c['expected_calls'],'answer':c['expected_answer']} for c in cases}
    responses=json.loads(json.dumps(responses))
    responses['case-001']['calls'][0]['arguments']['a']=999
    responses['case-002']['answer']=-1
    del responses['case-003']
    return responses

def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--demo',action='store_true'); group.add_argument('--responses',type=Path); group.add_argument('--export-prompts',action='store_true')
    p.add_argument('--output',type=Path,default=ROOT/'report.json')
    args=p.parse_args(); cases=json.loads((ROOT/'data'/'benchmark.json').read_text(encoding='utf-8'))
    if args.export_prompts:
        result={'tools':tool_specs(),'tasks':[{k:c[k] for k in ('id','prompt')} for c in cases]}
    else:
        responses=demo_responses(cases) if args.demo else json.loads(args.responses.read_text(encoding='utf-8'))
        result=evaluate(cases,responses)
        result['source']='synthetic oracle-derived demo' if args.demo else 'externally supplied traces; provenance not verified'
        print(json.dumps(result['overall'],indent=2))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(f'Wrote {args.output}')

if __name__=='__main__': main()
