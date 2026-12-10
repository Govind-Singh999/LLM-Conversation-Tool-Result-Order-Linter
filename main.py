"""Validate fictional chat role sequences and match assistant tool-call identifiers to subsequent tool results."""
import argparse, json, math, re, sys
from pathlib import Path
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal


def require(ok, message='invalid input'):
    if not ok: raise ValueError(message)


def fields(x, keys):
    require(isinstance(x,dict) and set(x)==set(keys.split()), 'invalid fields')
    return x


def rows(x, limit=10000):
    require(isinstance(x,list) and len(x)<=limit, 'invalid list')
    return x


def ident(s):
    require(isinstance(s,str) and bool(re.fullmatch(r'[A-Za-z0-9_.:-]{1,128}',s)), 'invalid identifier')
    return s


def integer(x, low=0, high=10**12):
    require(type(x) is int and low<=x<=high, 'invalid integer')
    return x


def unique_pairs(pairs):
    d={}
    for k,v in pairs:
        require(k not in d, 'duplicate JSON key')
        d[k]=v
    return d


def reject_constant(value):
    raise ValueError('nonfinite JSON constant')


def parse_json(text):
    return json.loads(text, object_pairs_hook=unique_pairs, parse_constant=reject_constant)

def analyze(p):
    fields(p,'messages'); pending=set(); used=set(); expected='user'; violations=[]
    for i,m in enumerate(rows(p['messages'])):
        require(isinstance(m,dict)); role=m.get('role'); require(role in ('system','user','assistant','tool'))
        if role=='system':
            fields(m,'role');
            if i!=0: violations.append({'index':i,'reason':'system_not_first'})
        elif role=='user':
            fields(m,'role');
            if pending or expected!='user': violations.append({'index':i,'reason':'unexpected_user'})
            else: expected='assistant'
        elif role=='assistant':
            fields(m,'role calls'); calls=[ident(x) for x in rows(m['calls'],100)]; require(len(set(calls))==len(calls))
            if pending or expected!='assistant': violations.append({'index':i,'reason':'unexpected_assistant'})
            elif used.intersection(calls): violations.append({'index':i,'reason':'reused_call_id'})
            else: pending.update(calls); used.update(calls); expected='assistant' if calls else 'user'
        else:
            fields(m,'role call_id'); key=ident(m['call_id'])
            if key not in pending: violations.append({'index':i,'reason':'unmatched_tool_result'})
            else: pending.remove(key)
    return {'valid_so_far':not violations,'violations':violations,'pending_results':len(pending),'next_role':'tool' if pending else expected}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    args=parser.parse_args()
    try:
        require(args.input.is_file(),'regular file required')
        with args.input.open('rb') as stream: data=stream.read(2_000_001)
        require(len(data)<=2_000_000,'input too large')
        print(json.dumps(analyze(parse_json(data)),indent=2,allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError):
        parser.exit(2,'Invalid input\n')

if __name__=='__main__': main()
