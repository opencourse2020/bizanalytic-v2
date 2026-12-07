# WP2 completion report · Analytical intellectual assets

**2026-12-07 · Complete for owner review. WP3 has not started.**

The strongest reusable assets are the business questions, evidence breakdowns and exception-review workflow. **Do not reuse the current annual savings headline or dispatch recommendations as validated results.** A single 20-load example reveals incompatible service rates and a proposed allocation that changes from an apparent $792 saving to at least $120 additional cost when lane demand is held fixed.

## Authority and baseline

- The owner approved WP1 and authorized P0-C tasks 4–7 in the P0-C-WP2 instruction. This was not reflected in project status at initialization. [Project status](../../PROJECT_STATUS.md) and [handoff](../../HANDOFF.md) now record the approval and this checkpoint. The [independent WP1 review](WP1_QUALITY_REVIEW.md) remains historical evidence. Its findings were considered independently. Prior approval did not establish that each defect had been repaired.
- Active V2 `D:/django/bizanalytic-v2`, branch `docs/p0-knowledge-extraction`, starting HEAD `adeb34e28c983a308239787b4d0db8e734c0a13f`. Local history shows that revision added the review file. The pre-existing untracked `.idea/` directory was excluded.
- Read-only V1 `D:/django/bizanalytic-v1`, main `bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5`. References resolve against that object. Baseline and follow-up status checks were clean. No production access, customer data, external AI, installation, application changes, branch merge or remote push.
- Reviewed the root governance files, original `prompts/P0-C.md`, discovery index, WP1 assessment documents, catalogs, proposed contract and quality review. All new conclusions are bounded by the local source and the stated tests. Metric rules, scoring policy, AI choices and the opportunity concept remain proposals.

## Assets and conclusions

| Work | Deliverables | Finding and reuse judgment |
|---|---|---|
| Task 4 | [05 · Catalog](05_V1_ANALYTICS_CATALOG.md), [06 · Correctness](06_ANALYTICAL_CORRECTNESS_ASSESSMENT.md), [51 entries in CSV](catalogs/metric_catalog.csv) and [JSON](catalogs/metric_catalog.json) | Retain exposure, segregated spend, cohorts, descriptive comparisons and review flags. The inventory includes gaps and proposed comparators. It does not claim 51 validated production KPIs. |
| Task 5 | [07 · Models](07_V1_OPTIMIZATION_MODEL_CATALOG.md), [08 · Validation](08_OPTIMIZATION_VALIDATION.md), [model CSV](catalogs/optimization_models.csv) | One continuous allocation LP and one non-optimizing fallback. Preserve baseline-versus-scenario reasoning, feasibility checks and the independent counterexamples. Rebuild constraints before operational use. |
| Task 6 | [09 · AI paths](09_V1_AI_PIPELINE_ASSESSMENT.md), [10 · Prompts](10_V1_PROMPT_CATALOG.md), [11 · Schemas](11_V1_REPORT_SCHEMA_ASSESSMENT.md), [13 sanitized prompt entries](catalogs/ai_prompts.csv) | Preserve plain-language explanations, quality reporting, action horizons and references. Compute numbers separately, validate claims and require deterministic fallback. |
| Task 7 | [12 · Methodology](12_V1_REPORT_METHODOLOGY.md), [13 · Financial ledger](13_FINANCIAL_CLAIMS_ASSESSMENT.md), [Opportunity Intelligence](proposals/OPPORTUNITY_INTELLIGENCE_CONCEPT.md) | Reuse the layered briefing, comparisons, invoice queue and follow-up actions. Require evidence, reconciled costs, feasible recommendations and independent outcome verification. |

## Findings that change decisions

1. **Service and eligibility.** The same closed 20 rows give 55% timely in report statistics and 0% in local carrier statistics. Driver screening also gives 0% and the fleet service component 0.1 points. With the source LP comparison all normalized successes vanish. A raw delivered label alone cannot prove timeliness. The missing-clock case yields 66.7% versus 50% on eligible pairs.
2. **Units, aggregation and inference.** $0.93 per aggregate mile, $0.95 per equally weighted load-mile rate and $0.20 surcharge per mile answer different questions. The local labels obscure the distinction. The lane cost basis omits the separate fuel amount in the fixture. Quartile asymmetry is mislabeled as variance. An odds ratio of six in the reference table means a probability ratio of two. MPG, contribution margin and driver causality lack their required inputs.
3. **Scoring and comparison.** The score can grade a single available dimension Elite and describe a 17-point decline as an improvement. Omitting an anomaly screen can increase points. A is cheaper and more reliable in the pooled example while B wins on both individual lanes. Historical pooled rates are unsafe for procurement.
4. **Allocation.** Ignored minimum share, incomplete share serialization, rounded current weights, aggregated service and collapsed termination states are source-visible. The fallback returned 75.4% for a carrier against a 70% LP cap. Capacity, mode, equipment, lane terms, integer demand, rate changes and contract commitments are absent from the implemented portfolio constraints. Independent solutions do not certify a V1 solver run.
5. **Financial credibility.** Annualization assumes every upload represents a repeatable month and combines overlapping screens without verifying costs, tariff rights or credits. Four sample invoice differences total $3,180.34 against $4,180 claimed. The parcel example gives $13,392 from quantity × price difference against $14,400 claimed. The overlap witness yields $110 conditional period net from $240 in candidates, with no defensible annual net.
6. **AI and report trust.** Both newer tiers use the advanced narrative selector. The legacy task has separate eligibility and a tuple-handling error. Specialist prompts demand excluded quality flags. Apostrophe replacement can corrupt JSON. Inconsistent field names, string booleans, unescaped content, UUID-only detail lookups and absent numerical grounding can mislead or expose report data. Deployment exposure is unverified. Retain the urgent WP1 ownership warning.

## Tests performed

| Check | Actual result |
|---|---|
| [Synthetic fixtures and exact commands](reference-datasets/README.md) | Five input files. Complete sets of 20 and 200 shipments plus 49 exception rows in six independent groups, small decision witnesses and 14 LP cases. No live data. |
| Independent standard-library calculations | Totals, clock comparisons, matched and row rates, group reversals, lane gaps, quartiles, driver SD, combinatorial Fisher probability, score examples and overlap reconciled to [expected results](reference-datasets/expected-results/metrics.json). |
| Exact rational feasible vertices and exhaustive two-carrier integer counts | All 14 case assertions passed, including impossible, missing-cost, multiple-optimum, capacity, incompatible, indivisible and negative-benefit cases. [Expected allocations](reference-datasets/expected-results/allocations.json). |
| Unmodified allowlisted definitions read from pinned Git blobs | 34 returned observations and two reproduced exceptions, TypeError for legacy tuple use and KeyError for entirely invalid dates. Pandas emitted chained-assignment warnings. [Recorded observations](reference-datasets/expected-results/isolated_v1_observations.json). |
| Independent replay of all three documented Python blocks | All three decoded outputs matched saved JSON exactly, including failures. Reproducibility is distinct from business validity. |
| Static schema and financial checks | Four inline OpenAI schemas extracted. The three specialist shapes were equal. A valid apostrophe-bearing JSON witness broke after the observed substitution. Seven assertions on sample arithmetic passed, documenting both agreeing and conflicting claims. Both consulting sample PDFs were inspected locally. |
| Catalog integrity | 51 metric, 13 prompt and 2 model records had unique IDs and complete fields. Metric CSV and JSON matched field for field. All 111 catalog path/range citations resolved in the pinned source. Range resolution verifies existence, not semantic accuracy. |

The isolated interpreter was Python 3.12.16, pandas 3.0.1 and NumPy 2.3.5. V1 `requirements/base.txt` specifies pandas 2.3.1 and PuLP 3.3.0. A different pandas environment can change imputation behavior. SciPy, scikit-learn and PuLP were unavailable in the assessment interpreter. The deployed environment was not queried. Django, database operations, migrations, Celery scheduling, V1 CBC execution, fitted forest, live Fisher library call, provider behavior, email, payment, PDF export and browser rendering were not tested.

## Missing evidence and owner decisions

| Owner decision | Evidence required before relying on results |
|---|---|
| Define shipment grain, duplicate and missing policies, completion and timeliness. | Reconciled raw status dictionary, promised and actual clocks, time zones, grace, due/open treatment and coverage threshold. |
| Select cost and exposure definitions by payer or carrier role. | Invoice components, inclusive/exclusive flags, currency, loaded/empty mileage, billed weight, actual fuel, revenue, variable costs and accounting period. |
| Decide eligible carrier comparisons and scenario requirements. | Comparable lanes, mode, service, equipment, quotes, volume tiers, capacity, contract minima, service floors, indivisibility and tolerance for uncertainty. |
| Decide whether to retain a fleet grade or only component evidence. | Outcome calibration, minimum coverage, benchmark provenance, stable populations and a policy for missing components. |
| Approve a financial evidence policy and whether to advance the opportunity concept. | Recovery confirmation, non-overlap rules, implementation and recurring costs, period and seasonal support, conservative ranges and realized-outcome ownership. |
| Decide report access, narrative scope and acceptable provider inputs. | Object ownership, expiry, report/tier mapping, redaction, retention, acceptable spend, audited schema, safe rendering and abstention policy. |

**Checkpoint.** The next action is project-owner review of WP2. No approval for WP3, production operations, implementation or external publication is inferred.

## Verification record

Repository checks used the following local commands from V2. The Windows sandbox failed during initialization, so local shell checks ran with approval. Tree and blob inspections used the V1 revision above. No working-tree copy of V1 was created.

```powershell
git --no-optional-locks status --short --branch
git rev-parse HEAD
git -C D:/django/bizanalytic-v1 --no-optional-locks status --short --branch
git -C D:/django/bizanalytic-v1 rev-parse HEAD
git -C D:/django/bizanalytic-v1 ls-tree -r --name-only bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5
git --no-optional-locks diff --check
```

The following audit blocks are independent of the application. They use the same PowerShell invocation as the [reference README](reference-datasets/README.md), with each Python body separately supplied on standard input. The replay reads only the three documented checks and should be run from this reviewed revision.

<details>
<summary>Repeat the three saved-result comparisons</summary>

```python
from pathlib import Path
import io,contextlib,re,json
r=Path('docs/p0-discovery/reference-datasets')
checks=re.findall(chr(96)*3+'python\n(.*?)\n'+chr(96)*3,(r/'README.md').read_text(encoding='utf-8'),re.S)
assert len(checks)==3
for src,filename in zip(checks,['metrics','allocations','isolated_v1_observations']):
    result=io.StringIO()
    with contextlib.redirect_stdout(result):
        exec(compile(src,'WP2_'+filename,'exec'),{})
    out=json.loads(result.getvalue())
    assert out==json.loads((r/'expected-results'/(filename+'.json')).read_text(encoding='utf-8')),filename
    print(filename,'exact JSON replay matched')
    if filename.startswith('isolated'):
        print('observations',sum('observed' in v for v in out.values() if isinstance(v,dict)))
        print('exceptions',{k:v['exception'] for k,v in out.items() if isinstance(v,dict) and 'exception' in v})
```

</details>

<details>
<summary>Check the four schema declarations and sample arithmetic</summary>

```python
import subprocess, re, ast, pathlib
v1='D:/django/bizanalytic-v1'
revision='bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5'
def src(path):
    return subprocess.check_output(['git','-C',v1,'show',revision+':'+path]).decode('utf-8-sig').splitlines()
import json, math
U='bizanalytic/logiflex/utils/'
T='bizanalytic/templates/logiflex/'
def line(f,n):return src(f)[n-1]
la=ast.parse('\n'.join(src(U+'local_analytics.py')))
calls=[x for x in ast.walk(la) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and x.func.attr=='create' and x.lineno in (844,937,1062,1193)]
assert len(calls)==4
shapes={}
for x in calls:
    spec=ast.literal_eval(next(a.value for a in x.keywords if a.arg=='text'))['format']
    schema=spec['schema']
    assert schema['required']==['summary_json']
    block=schema['properties']['summary_json']
    assert set(block['properties'])==set(block['required'])
    assert 'strict' not in spec
    shapes[x.lineno]=block
assert shapes[937]==shapes[1062]==shapes[1193]
assert 'data_quality' in shapes[844]['required'] and 'data_quality' not in shapes[937]['properties']
print('Responses schemas',len(calls),sorted(shapes[844]['required']),sorted(shapes[937]['required']))
print('Statements',[(x,shapes[x].get('additionalProperties')) for x in shapes])
r=src(U+'report_generator.py')
assert all('.replace(' in r[n-1] for n in [574,699])
valid=json.dumps({'text':"Fleet's costs"})
try:json.loads(valid.replace("'",'"'))
except json.JSONDecodeError:print('apostrophe substitution breaks a valid JSON witness')
else:raise AssertionError()
assert (bool('False'),bool(False))==(True,False)
for f,n in [(T+'samplereport.html',352),(U+'sample_report_data.json',10),(U+'sample_report_data.json',9),(T+'freightops-report-template.html',879),(T+'freightops-report-template.html',1057),(T+'freight-health-check.html',339)]:
 print(f.split('/')[-1],n,re.findall(r'[$]?[0-9]+(?:[,.][0-9]+)*[kK%]?',line(f,n)))
for f in ['prompts.py','report_generator.py','or_models.py','local_analytics.py']:
 print(f,len(src(U+f)))
print('Zone weighted rates',sum(x*y for x,y in zip([12,15,18],[4.8,5.4,6.2]))/45,sum(x*y for x,y in zip([22,16,11,6],[7.8,8.9,10.2,12.4]))/55)
print('zone relocation gross',48000*.55*.34*(9.14-5.47))
print('carrier shift implied',36*.35*96*12,142*.31*.4*96*4)
print('recalculated impacts',56/41.7, (56/44)/(41.7/58.3),(.56-.417)*.35*36/127)
assert 18240+12100+8160+4180==42680
assert sum([142000-104000,168000-118000,281272-99638,152400-104000])==318034
assert sum([1672,440,480,420,380,448])==3840
assert 14200+11520+8400+4300==38420
assert 14400+9600+7200==31200
assert 4320*(720-410)==1339200 and 21360*230==4912800
assert 3000*320==960000
print('7 sample arithmetic assertions passed')

```

</details>

<details>
<summary>Check catalog parity, path ranges, fixtures and relative links</summary>

```python
import subprocess, re, ast, pathlib
v1='D:/django/bizanalytic-v1'
revision='bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5'
def src(path):
    return subprocess.check_output(['git','-C',v1,'show',revision+':'+path]).decode('utf-8-sig').splitlines()
import csv, json, io, contextlib, functools
from pathlib import Path
root=Path('docs/p0-discovery')
ref=root/'reference-datasets'
lines=functools.lru_cache(None)(src)
def read(p):return p.read_text(encoding='utf-8-sig')
def js(p):
 def fail(v):raise ValueError(v)
 return json.loads(read(p),parse_constant=fail)
nrefs=0
for name,idkey,loc,expected in [('metric_catalog','metric_id','implementation_location',51),('ai_prompts','prompt_id','source_location',13),('optimization_models','model_id','source_files',2)]:
    path=root/'catalogs'/(name+'.csv')
    with path.open(newline='',encoding='utf-8-sig') as f:
        rdr=csv.DictReader(f,strict=True)
        rows=list(rdr)
        assert len(set(rdr.fieldnames))==len(rdr.fieldnames)
    assert len(rows)==len(set(r[idkey] for r in rows))==expected
    assert all(None not in r and all(v and v.strip() for v in r.values()) for r in rows)
    if name=='metric_catalog':assert rows==js(path.with_suffix('.json'))
    for r in rows:
        for locref in r[loc].split(' + '):
            path,lo,hi=re.fullmatch(r'(.+\.py):(\d+)-(\d+)',locref).groups()
            assert 1<=int(lo)<=int(hi)<=len(lines(path)),(r[idkey],path,lo,hi,len(lines(path)))
            nrefs+=1
    print(name,len(rows),'rows',len(rows[0]),'fields')
print('valid catalog source ranges',nrefs)
for f in ref.rglob('*.json'):assert js(f)['synthetic']==True
for f,n in [('shipments_20',20),('shipments_200',200),('exceptions',49)]:
 with (ref/'datasets'/(f+'.csv')).open(newline='',encoding='utf-8-sig') as s:
    rr=list(csv.DictReader(s,strict=True))
    assert len(rr)==n and all(None not in r and None not in r.values() for r in rr)
assert [r['id'] for r in js(ref/'datasets/allocation_cases.json')['cases']]==list(js(ref/'expected-results/allocations.json')['cases'])
assert len(js(ref/'expected-results/allocations.json')['cases'])==14
print('5 synthetic input shapes and 3 result files valid')
links=0
docs=list(root.rglob('*.md'))+[Path('PROJECT_STATUS.md'),Path('HANDOFF.md')]
for f in docs:
    txt=read(f)
    prose=re.sub(chr(96)*3+r'.*?'+chr(96)*3,'',txt,flags=re.S)
    for key in re.findall(r'\[[^\]\n]*\]\(([^)]+)\)',prose):
        if '://' in key or key.startswith('#'):continue
        assert (f.parent/key.split('#')[0]).is_file(),(str(f),key)
        links+=1
print('markdown files',len(docs),'valid relative file links',links)
for f in root.glob('0[5-9]_*.md'):
    assert read(f).startswith('# ')
for f in list(root.glob('0[5-9]_*.md'))+list(root.glob('1[0-3]_*.md'))+[root/'proposals/OPPORTUNITY_INTELLIGENCE_CONCEPT.md',ref/'README.md']:
    txt=read(f)
    assert not re.search(r'(?:[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[a-zA-Z]+|(?:sk|pk|rk|whsec)[_-](?:live|test)[_-][\w-]{10,}|(?:api_key|password|download_code)\s*=\s*["\x27][^"\x27]+)',txt),str(f)
    assert txt.count(chr(96))%2==0,str(f)
    prior=0
    for l in txt.splitlines():
        if l.startswith('|') and l.endswith('|'):
            assert not prior or prior==l.count('|'),(str(f),l[:130])
            prior=l.count('|')
        else:prior=0
print('document structure and sensitive-pattern check passed')
```

</details>
