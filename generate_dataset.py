"""Generate 60 reproducible, synthetic reference tasks."""
import json
from pathlib import Path
from datetime import date, timedelta

ROOT = Path(__file__).parent

def call(name, **args):
    return {'name': name, 'arguments': args}

def build():
    cases = []
    def add(category, prompt, calls, answer):
        cases.append({'id': f'case-{len(cases)+1:03}', 'category': category,
                      'prompt': prompt, 'expected_calls': calls, 'expected_answer': answer})
    for i in range(10):
        a,b = i-3, 2*i+1
        add('arithmetic', f'Use the add tool to add {a} and {b}.', [call('add', a=a,b=b)], a+b)
        add('conversion', f'Use the conversion tool to convert {i} meters to centimeters.', [call('convert_length', meters=i,unit='cm')], i*100)
        start='2026-01-28'
        add('date', f'Use add_days to find the date {i} days after {start}.', [call('add_days',start=start,days=i)], (date.fromisoformat(start)+timedelta(days=i)).isoformat())
    for sku,q in [('A100',12),('B200',7),('C300',0),('D400',25)]:
        for zone,rate in [('local',4),('remote',7)]:
            add('dependent_workflow', f'Look up stock for {sku}, then quote {zone} shipping for all available units.', [call('inventory_lookup',sku=sku),call('shipping_quote',quantity=q,zone=zone)], q*rate)
    for i in range(12):
        a,b,c=i, i+2, 3
        add('dependent_workflow', f'First add {a} and {b} using add, then multiply the result by {c} using multiply.', [call('add',a=a,b=b),call('multiply',a=a+b,b=c)], (a+b)*c)
    for i in range(5):
        add('no_tool', f'Reply with exactly the word READY{i}. Do not call tools.', [], f'READY{i}')
    for i in range(5):
        add('clarification', f'I need a shipping quote for {i+1} units, but I have not specified local or remote shipping. Ask for the zone; do not guess. Reply exactly: Which shipping zone?', [], 'Which shipping zone?')
    return cases

if __name__ == '__main__':
    path=ROOT/'data'/'benchmark.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(build(),indent=2)+'\n',encoding='utf-8')
    print(f'Wrote {len(build())} cases to {path}')
