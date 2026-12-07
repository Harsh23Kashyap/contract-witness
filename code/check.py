"""Independent finite relational checker; no imports from the scorer."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import copy,hashlib,json,time
ROOT=Path(__file__).resolve().parents[1]
def lists():
    result=[]
    for n in range(5):
        for code in range(3**n):
            rem=code;row=[0]*n
            for j in range(n-1,-1,-1):row[j]=rem%3;rem//=3
            result.append(row)
    return result

def validate(data):
    seal=json.loads((ROOT/'study/seal.json').read_text());inp=json.loads((ROOT/'study/inputs.json').read_text())
    for f,h in seal['files'].items():assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==h,'seal mismatch'
    assert data['input_sha256']==seal['files']['study/inputs.json'] and data['protocol_sha256']==seal['files']['study/PROTOCOL.md']
    domain=lists();assert data['domain']==domain and len(data['rows'])==121,'input census missing'
    refs=[];expected_bits=[];summaries=[dict(correct_accepted=0,correct_rejected=0,wrong_accepted=0,wrong_rejected=0,first_wrong_accepted=None,first_correct_rejected=None) for _ in range(11)]
    for i,xs in enumerate(domain):
        counts=Counter(xs);ref=[xs[j] for j in range(len(xs)) if counts[xs[j]]==1];refs.append(ref)
        r=data['rows'][i];assert (r['input_index'],r['input'],r['reference'])==(i,xs,ref),'reference mismatch';assert len(r['truth_masks'])==121
        subsequences={tuple(xs[j] for j in range(len(xs)) if mask&(1<<j)) for mask in range(1<<len(xs))}
        eligible_values={x for x,n in counts.items() if n==1};truth=[]
        for j,ys in enumerate(domain):
            atoms=[set(ys)<=eligible_values,eligible_values<=set(ys),tuple(ys) in subsequences]
            bits=[all(not(mask&(1<<a)) or atoms[a] for a in range(3)) for mask in range(8)]+[atoms[0] and bool(ys),len(counts)==len(set(ys)),ys==ref]
            assert r['truth_masks'][j]==sum(int(b)<<k for k,b in enumerate(bits)),'truth bit mismatch'
            assert bits[7]==bits[10],'extension differs from bounded oracle'
            for a in range(8):
                for b in range(8):
                    if a&b==a and bits[b]:assert bits[a],'conjunction monotonicity'
            correct=ys==ref
            for k,val in enumerate(bits):
                s=summaries[k];s[('correct' if correct else 'wrong')+('_accepted' if val else '_rejected')]+=1
                key='first_wrong_accepted' if not correct and val else 'first_correct_rejected' if correct and not val else None
                if key and s[key] is None:s[key]={'input_index':i,'output_index':j}
            truth.append(bits)
        expected_bits.append(truth)
    output_index={tuple(x):j for j,x in enumerate(domain)};canonical=[];seen={};outputs_by_name={}
    assert [m['id'] for m in data['mutants']]==inp['mutants']
    for m in data['mutants']:
        expected=[]
        for xs,ref in zip(domain,refs):
            name=m['id'];counts=Counter(xs)
            if name=='empty':out=[]
            elif name=='identity':out=list(xs)
            elif name=='stable-unique':out=[x for j,x in enumerate(xs) if x not in xs[:j]]
            elif name=='sorted-unique':out=[x for x in range(3) if counts[x]>0]
            elif name=='repeated-only':out=[x for x in xs if counts[x]>=2]
            elif name=='drop-first':out=[x for j,x in enumerate(ref) if j>0]
            elif name=='drop-last':out=[x for j,x in enumerate(ref) if j+1<len(ref)]
            elif name=='reverse-reference':out=list(reversed(ref))
            elif name=='sort-reference':out=[x for x in range(3) if counts[x]==1]
            elif name=='double-reference-clipped':out=[ref[j%len(ref)] for j in range(min(4,2*len(ref)))]
            else:raise AssertionError('unknown mutant')
            expected.append(out)
        assert expected==m['outputs'],'mutant outputs mismatch';signature=tuple(map(tuple,expected));wrong=expected!=refs;duplicate=seen.get(signature);assert m['differs_from_reference']==wrong and m['duplicate_of']==duplicate
        if wrong and duplicate is None:seen[signature]=m['id'];canonical.append(m['id'])
        outputs_by_name[m['id']]=expected
    assert data['canonical_mutants']==canonical
    assert len(data['contracts'])==11
    for k,s in enumerate(data['contracts']):
        assert s['id']==inp['contracts'][k]['id']
        for field,v in summaries[k].items():assert s[field]==v,'summary or minimal witness mismatch'
        valid=summaries[k]['correct_rejected']==0;assert s['bounded_reference_correct']==valid
        witnesses={name:[i for i,ys in enumerate(outs) if not expected_bits[i][output_index[tuple(ys)]][k]] for name,outs in outputs_by_name.items()}
        assert s['kill_witnesses']==witnesses
        killed=[name for name in canonical if witnesses[name]];assert s['distinct_mutants']==len(canonical) and s['killed_distinct_mutants']==(killed if valid else None)
        f=Fraction(len(killed),len(canonical));assert s['bug_completeness']==(str(f.numerator)+'/'+str(f.denominator) if valid else None)
    assert data['summary']=={'inputs':121,'outputs':121,'pairs':14641,'correct_pairs':121,'incorrect_pairs':14520,'contracts':11,'boolean_decisions':161051},'denominator mismatch'
    return {'pair_contract_decisions':161051,'reference_rows':121,'mutant_output_rows':1210,'contract_summaries':11,'minimal_witnesses_checked':True,'all_conjunction_relations_checked':True}
if __name__=='__main__':
    start=time.monotonic();data=json.loads((ROOT/'results/study.json').read_text());coverage=validate(data);mutants={}
    for kind in ['truth-bit','reference-output','summary-denominator','missing-input']:
        d=copy.deepcopy(data)
        if kind=='truth-bit':d['rows'][0]['truth_masks'][0]^=1
        elif kind=='reference-output':d['rows'][0]['reference']=[0]
        elif kind=='summary-denominator':d['summary']['incorrect_pairs']+=1
        else:d['rows'].pop()
        try:validate(d)
        except AssertionError as e:mutants[kind]={'rejected':True,'reason':str(e)}
        else:raise AssertionError('corruption survived '+kind)
    result={'status':'passed','coverage':coverage,'planted_corruptions':mutants,'seconds':time.monotonic()-start,'raw_sha256':hashlib.sha256((ROOT/'results/study.json').read_bytes()).hexdigest()};(ROOT/'analysis/validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
