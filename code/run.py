"""A finite, authored input/output study of postcondition obligations."""
from itertools import product
from pathlib import Path
from fractions import Fraction
import argparse, hashlib, json, time
ROOT=Path(__file__).resolve().parents[1]
def domain():return [list(xs) for n in range(5) for xs in product(range(3),repeat=n)]
def reference(xs):return [x for x in xs if xs.count(x)==1]
def obligations(xs,ys):
    eligible=all(xs.count(y)==1 for y in ys)
    coverage=all(x in ys for x in xs if xs.count(x)==1)
    cursor=0
    for y in ys:
        while cursor<len(xs) and xs[cursor]!=y:cursor+=1
        if cursor==len(xs):return eligible,coverage,False
        cursor+=1
    return eligible,coverage,True

def decisions(xs,ys):
    atoms=obligations(xs,ys)
    result=[all(atoms[k] for k in range(3) if mask&(1<<k)) for mask in range(8)]
    return result+[atoms[0] and len(ys)>0,len(set(xs))==len(set(ys)),ys==reference(xs)]
def perturb(name,xs):
    ref=reference(xs)
    if name=='empty':return []
    if name=='identity':return xs[:]
    if name=='stable-unique':return list(dict.fromkeys(xs))
    if name=='sorted-unique':return sorted(set(xs))
    if name=='repeated-only':return [x for x in xs if xs.count(x)>1]
    if name=='drop-first':return ref[1:]
    if name=='drop-last':return ref[:-1]
    if name=='reverse-reference':return ref[::-1]
    if name=='sort-reference':return sorted(ref)
    if name=='double-reference-clipped':return (ref+ref)[:4]
    raise ValueError(name)
def run():
    inp=json.loads((ROOT/'study/inputs.json').read_text());seal=json.loads((ROOT/'study/seal.json').read_text())
    for file,sha in seal['files'].items():assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==sha
    values=domain();rows=[];summaries=[{'id':x['id'],'correct_accepted':0,'correct_rejected':0,'wrong_accepted':0,'wrong_rejected':0,'first_wrong_accepted':None,'first_correct_rejected':None} for x in inp['contracts']]
    for i,xs in enumerate(values):
        ref=reference(xs);truth=[]
        for j,ys in enumerate(values):
            bits=decisions(xs,ys);truth.append(sum((1<<k) for k,b in enumerate(bits) if b));correct=ys==ref
            for k,accepted in enumerate(bits):
                summaries[k][('correct' if correct else 'wrong')+('_accepted' if accepted else '_rejected')]+=1
                key='first_wrong_accepted' if not correct and accepted else 'first_correct_rejected' if correct and not accepted else None
                if key and summaries[k][key] is None:summaries[k][key]={'input_index':i,'output_index':j}
        rows.append({'input_index':i,'input':xs,'reference':ref,'truth_masks':truth})
    mutants=[];seen={};canonical=[]
    for name in inp['mutants']:
        outputs=[perturb(name,xs) for xs in values];signature=json.dumps(outputs,separators=(',',':'));wrong=outputs!=[r['reference'] for r in rows]
        representative=seen.get(signature)
        if wrong and representative is None:seen[signature]=name;canonical.append(name)
        mutants.append({'id':name,'outputs':outputs,'differs_from_reference':wrong,'duplicate_of':representative})
    for k,s in enumerate(summaries):
        s['bounded_reference_correct']=s['correct_rejected']==0;s['kill_witnesses']={}
        for m in mutants:
            hits=[i for i,(xs,ys) in enumerate(zip(values,m['outputs'])) if not decisions(xs,ys)[k]]
            s['kill_witnesses'][m['id']]=hits
        kills=[name for name in canonical if s['kill_witnesses'][name]]
        s['distinct_mutants']=len(canonical);s['killed_distinct_mutants']=kills if s['bounded_reference_correct'] else None
        f=Fraction(len(kills),len(canonical)) if s['bounded_reference_correct'] and canonical else None
        s['bug_completeness']=str(f.numerator)+'/'+str(f.denominator) if f is not None else None
    return {'schema':'contract-witness-results-v1','input_sha256':seal['files']['study/inputs.json'],'protocol_sha256':seal['files']['study/PROTOCOL.md'],'domain':values,'rows':rows,'mutants':mutants,'canonical_mutants':canonical,'summary':{'inputs':121,'outputs':121,'pairs':14641,'correct_pairs':121,'incorrect_pairs':14520,'contracts':11,'boolean_decisions':161051},'contracts':summaries}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',default=str(ROOT/'results/study.json'));a=ap.parse_args();t=time.monotonic();out=run();path=Path(a.output);path.parent.mkdir(exist_ok=True,parents=True);path.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(json.dumps({'seconds':time.monotonic()-t,'raw_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'summary':out['summary'],'contracts':[{k:c[k] for k in ['id','correct_rejected','wrong_accepted','bug_completeness']} for c in out['contracts']],'canonical_mutants':out['canonical_mutants']}))
