"""Offline exact tool sequence checks."""
import argparse,json,sys,re
from pathlib import Path

STARTER=Path(__file__).with_name('starter.json')


def unique(pairs):
    result=dict(pairs)
    if len(result)!=len(pairs): raise ValueError('duplicate key')
    return result


def read(path): return json.loads(Path(path).read_text(encoding='utf8'),object_pairs_hook=unique)


def evaluate(suite,observed=None):
    cases=suite['cases']
    if not isinstance(cases,list) or not cases: raise ValueError('empty cases')
    ids=set(); results=[]
    for case in cases:
        key=case['id']
        if not re.fullmatch('[A-Za-z0-9.-]+',key) or key in ids: raise ValueError('invalid id')
        ids.add(key)
        expected=case['expect']; actual=case['actual'] if observed is None else observed[key]
        for seq in (expected,actual):
            if not isinstance(seq,list) or not all(isinstance(s,str) and s.strip() for s in seq): raise ValueError('expected list of tool names')
        results.append(dict(id=key,passed=actual==expected,expected=expected,actual=actual))
    if observed is not None and observed.keys()!=ids: raise ValueError('IDs differ')
    return dict(total=len(results),passed=sum(r['passed'] for r in results),results=results)


def main(argv=None):
    parser=argparse.ArgumentParser(prog='agent-eval-core')
    parser.add_argument('command',choices=['run']); parser.add_argument('suite',nargs='?',default=STARTER)
    parser.add_argument('--observed'); parser.add_argument('-o','--output')
    a=parser.parse_args(argv)
    try:
        observed=read(a.observed) if a.observed is not None else None
        if a.observed is not None and not isinstance(observed,dict): raise ValueError('expected object')
        report=evaluate(read(a.suite),observed)
        text=json.dumps(report,indent=2)
        if a.output: Path(a.output).write_text(text+'\n',encoding='utf8')
        else: print(text)
        return int(report['passed']!=report['total'])
    except (KeyError,TypeError,ValueError,OSError,AttributeError,RecursionError) as error:
        print('Invalid suite or observations:',type(error).__name__,file=sys.stderr)
        return 2
