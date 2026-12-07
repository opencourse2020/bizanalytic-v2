# WP2 synthetic reference cases

All names, identifiers, dates, amounts and operating conditions here are invented. Use these as counterexamples and regression expectations only. No production extracts, external rates or verified customer savings are present. Version `WP2-1` is an assessment fixture version. The [draft data contract](../proposals/PROPOSED_V2_DATA_CONTRACT.md) is still open.

## Inputs and independent answers

| Input | Construction and question | Answer |
|---|---|---|
| [20 shipments](datasets/shipments_20.csv) | Two carriers, two directed lanes, unequal mix, January 1–20. Compare within-lane and pooled costs and service. | [metrics](expected-results/metrics.json) → shipments_20 |
| [200 shipments](datasets/shipments_200.csv) | Balanced carrier by lane, January 1–28. For zero-based row i, k=(37i+17) mod 200. Odd k is Far. A if k mod 4 < 2. Base 200 + 100 if Far + 20 if B + 500 if k=0. Late if k mod 5=0. | [metrics](expected-results/metrics.json) → shipments_200, one injected high charge T060 |
| [49 exception rows](datasets/exceptions.csv) | Run each CaseID separately. Identity collisions and missing IDs, incomplete times/open loads, nonpositive values and mixed units of account, entirely invalid dates, zero-IQR peers, driver comparison. | [metrics](expected-results/metrics.json) → exceptions |
| [Small witnesses](datasets/counterexamples.json) | Fixed-margins test, spread, overlapping interventions, absence of measured gallons, three direct score inputs. | [metrics](expected-results/metrics.json) → counterexamples |
| [14 allocations](datasets/allocation_cases.json) | Two carriers ordered A then B. Period shipment demand, current counts, unit USD, probability, service floor, share cap and optional independent capacity limits. | [allocations](expected-results/allocations.json) and [validation](../08_OPTIMIZATION_VALIDATION.md) |

For the two complete shipment sets, one row is a distinct completed load. Distance is positive loaded miles, weight is pounds, all charges are USD, base excludes the separate fuel surcharge and accessorial. The synthetic $4/gallon field tests a legacy assumption. There are no purchased gallons. Mode, equipment and service are fixed. Actual and planned durations share a start and clock. Timely means completed with both valid durations and actual ≤ planned, with zero grace. No claim is made that legacy uploads meet these conditions.

The oracle uses independent arithmetic, inclusive linear quartiles and exact rational boundaries. Some expected decisions (quarantine, suppress unsupported quantities, avoid pooling currencies) are explicit review judgments. Null means evidence insufficient. A report can reproduce a legacy formula and fail the business test. Compare money before display rounding, allowing half a cent for two-decimal amounts and half the last displayed unit for rates. Counts, memberships, execution states and rational boundaries must agree exactly. Independent regression and rounding checks appear in [06](../06_ANALYTICAL_CORRECTNESS_ASSESSMENT.md).

## Runtime observations

[Observed isolated V1 output](expected-results/isolated_v1_observations.json) records exceptions and warnings as data. Only unmodified, allowlisted function definitions from the pinned Git blobs ran, in memory, against invented rows. No settings, module initializers, database, network, provider, application task or solver ran. Python 3.12.16, pandas 3.0.1 and NumPy 2.3.5 differ from a deployment reconstruction. Chained assignment warnings and missing-value behavior are specific to this environment. The local KPI helper was tested both with the tuple as passed by legacy code and separately on its first element to diagnose the next stage.

Keys prefixed by 20 or 200 refer to the complete sets. Arrays in order are as follows.

- `clean` gives closed, open, unknown counts. `carrier` and `driver` give fleet percentages. `route` gives mean and median base cost per mile.
- `lanes` gives spend, reference rate, period gap, displayed annual amount and flags. `spc` and `drivers` give summary, threshold, flagged IDs, count using string truthiness, period and annual gap. `iqr` and `fences` give count, percent, period and annual gap, IDs.
- `score`, `no_screen` and the three direct score cases give composite, grade, dimensions in source order and projected change. `no_screen` omits anomaly evidence. `exposure` gives the three clean counts, report percentage, missing closed base count and open exposure. `invalid` gives retained rows, infinite base rates and infinite speeds.
- `local_route` and `local_driver` discard the group index during record conversion. Use them for field values only. The fallback was called directly. Its own message does not establish automatic fallback reachability.

## Reproduction record

From the V2 root use an isolated Python interpreter. The first two blocks require only the standard library. The third requires the stated scientific libraries and the local read-only V1 Git objects. Review the pinned definitions before replay. Each block is standalone and prints JSON to stdout. These are assessment checks, with no application or installation step.

```powershell
# $body is the content of one Python block below, without its Markdown fences.
$body | & 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1205-1369-0_26.1205.1369.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' -I -B -X utf8 -
```

### Independent shipment arithmetic

```python
from pathlib import Path
import csv, json, math
from statistics import mean, median, stdev, quantiles
from fractions import Fraction as Q
from collections import Counter, defaultdict
root=Path('docs/p0-discovery/reference-datasets')
data=root/'datasets'
def loadcsv(name):
    with (data/name).open(newline='',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f,strict=True))
def loadjson(name):
    return json.loads((data/name).read_text(encoding='utf-8-sig'))
def write_result(value):
    print(json.dumps(value,indent=2,allow_nan=False))
def summarize(rows):
    n=len(rows)
    assert len({r['ShipmentID'] for r in rows})==n
    assert all(r['Currency']=='USD' and r['Completed']=='1' and int(r['Distance_Miles'])>0 for r in rows)
    values=lambda key:[int(r[key]) for r in rows]
    rate=lambda x:round(x,8)
    on_time=[int(r['DeliveryTime_hrs'])<=int(r['PlannedDelivery_hrs']) for r in rows]
    assert all((row['DeliveryStatus']=='On-Time')==ok for row,ok in zip(rows,on_time))
    f,u,a,d,w=(values(key) for key in ['FreightCost_USD','FuelCost_USD','AccessorialCharges','Distance_Miles','LoadWeight_lbs'])
    bycarrier={}
    for c in ['A','B']:
        subset=[r for r in rows if r['CarrierName']==c]
        bycarrier[c]={}
        for lane in ['Near','Far','all']:
            rr=[r for r in subset if lane=='all' or r['DestinationCity']==lane]
            bycarrier[c][lane]={'rows':len(rr),'on_time':sum(int(r['DeliveryTime_hrs'])<=int(r['PlannedDelivery_hrs']) for r in rr),
                                'mean_base_usd':rate(mean(int(r['FreightCost_USD']) for r in rr))}
    both=[x+y+z for x,y,z in zip(f,u,a)]
    anomaly=[]
    for c in ['A','B']:
        for dest in ['Near','Far']:
            pairs=[(r['ShipmentID'],t) for r,t in zip(rows,both) if r['CarrierName']==c and r['DestinationCity']==dest]
            if len(pairs)<3: continue
            q1,mid,q3=quantiles([t for _,t in pairs],method='inclusive')
            for sid,t in pairs:
                if t>q3+1.5*(q3-q1):
                    anomaly.append({'id':sid,'amount':t,'median':mid,'difference':t-mid})
    billed=[x+y for x,y in zip(f,a)]
    ref=median(x/y for x,y in zip(billed,d))
    gap=sum(max(0,sum(t-ref*m for t,m,rr in zip(billed,d,rows) if rr['DestinationCity']==lane)) for lane in ['Near','Far'])
    return dict(lane_screen_median=ref,lane_screen_gap=round(gap,2),rows=n,valid_rows=n,invalid_rows=0,on_time=sum(on_time),completed=n,on_time_pct=100*sum(on_time)/n,
        period_start=min(r['Date_ship'] for r in rows),period_end=max(r['Date_ship'] for r in rows),
        base=sum(f),fuel_surcharge=sum(u),accessorial=sum(a),separate_charge_total=sum(both),miles=sum(d),pounds=sum(w),
        base_per_shipment=rate(mean(f)),base_per_mile=rate(sum(f)/sum(d)),row_mean_base_per_mile=rate(mean(x/y for x,y in zip(f,d))),
        mean_row_base_per_pound=rate(mean(x/y for x,y in zip(f,w))),base_per_pound=rate(sum(f)/sum(w)),
        all_in_per_mile=rate(sum(both)/sum(d)),base_plus_accessorial=sum(f)+sum(a),fuel_surcharge_per_mile=rate(sum(u)/sum(d)),
        segments=bycarrier,iqr_high=anomaly)
r20=summarize(loadcsv('shipments_20.csv'))
r200=summarize(loadcsv('shipments_200.csv'))
assert (r20['base'],r20['miles'],r20['on_time'],r20['separate_charge_total'])==(5580,6000,11,6980)
assert (r200['base'],r200['on_time'],len(r200['iqr_high']))==(52500,160,1)
g=defaultdict(list)
for row in loadcsv('exceptions.csv'): g[row['CaseID']].append(row)
assert sum(map(len,g.values()))==49
invoice=[sum(int(r[x]) for x in ['FreightCost_USD','FuelCost_USD','AccessorialCharges']) for r in g['fences']]
q1,med,q3=quantiles(invoice,method='inclusive')
bydrv=defaultdict(list)
for r in g['drivers']: bydrv[r['DriverName']].append(int(r['FreightCost_USD'])/int(r['Distance_Miles']))
avgs=list(map(mean,bydrv.values()))
mean_d=mean(avgs)
sd=stdev(avgs)
ex=loadjson('counterexamples.json')
a,b=ex['odds']['A']
c,d=ex['odds']['B']
dist=[math.comb(a+c,k)*math.comb(b+d,a+b-k)/math.comb(a+b+c+d,a+b) for k in range(max(0,a+b-(b+d)),min(a+c,a+b)+1)]
p=sum(t for t in dist if t<=math.comb(a+c,a)*math.comb(b+d,b)/math.comb(a+b+c+d,a+b)+1e-12)
s=ex['overlap']
recurrent=s['shift_saving']+s['lane_saving']-s['lane_contained_in_shift']
net=recurrent+s['confirmed_one_time_refund']-s['implementation_cost_once']
assert (r20['lane_screen_gap'],r200['lane_screen_gap'])==(70,8500)
assert net==110 and (q1,med,q3)==(130,130,130)
def sigmoid(v,m,k):return 100/(1+math.exp(-k*(v-m)))
score_parts=[round(sigmoid(100,75,.1),1),round(.6*sigmoid(-100,50,.08)+40,1),round(.7*sigmoid(50,40,.08)+15,1),round(.4*sigmoid(1,5,.5),1)]
composite=round(sum(v*w for v,w in zip(score_parts,[30,25,20,15]))/90)
result={'schema_version':'WP2-1','synthetic':True,'shipments_20':r20,'shipments_200':r200,
'exceptions':{'group_rows':{k:len(v) for k,v in g.items()},'identity':{'eligible_before_review':0,'conflict_rows':2,'missing_key_rows':2},
'exposure':{'known_total_status_timely_denominator':2,'on_time':1,'in_transit_base':700,'unknown_status_rows':1,'missing_base_rows':1,'observed_base_mean_all_statuses':450},
'invalid':{'rows_requiring_review':6,'pool_costs':False},'bad_dates':{'eligible_for_period':0},
'fences':{'q1':q1,'median':med,'q3':q3,'low_count':sum(i<med for i in invoice),'high_count':sum(i>med for i in invoice),'high_gap_usd':sum(max(0,i-med) for i in invoice),'verified_refund':None},
'drivers':{'driver_means':avgs,'mean':mean_d,'sample_sd':round(sd,8),'upper_1_5_sigma':round(mean_d+1.5*sd,8),'screened':['D5'],'estimated_gap_if_equal_mix_usd':round((3-mean_d)*500,2),'causal_savings':None}},
'counterexamples':{'odds_ratio':a*d/(b*c),'risk_ratio':(a/(a+b))/(c/(c+d)),'two_sided_fisher':round(p,8),'variability_sample_sd':{k:stdev(v) for k,v in ex['variability'].items()},'net_period_usd':net,'distinct_recurring_period_gross':recurrent,'refund_once':40,'annualized_net':None,'measured_mpg':None,'direct_score_reproduction':{'status_only':round(sigmoid(100,75,.1)),'no_dimensions':'Insufficient data','four_available_dimensions':score_parts,'renormalized_composite':composite}}}
write_result(result)
```

### Independent optimization arithmetic

```python
from pathlib import Path
import csv, json, math
from statistics import mean, median, stdev, quantiles
from fractions import Fraction as Q
from collections import Counter, defaultdict
root=Path('docs/p0-discovery/reference-datasets')
data=root/'datasets'
def loadcsv(name):
    with (data/name).open(newline='',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f,strict=True))
def loadjson(name):
    return json.loads((data/name).read_text(encoding='utf-8-sig'))
def write_result(value):
    print(json.dumps(value,indent=2,allow_nan=False))
def solve(case, use_caps):
    a,b=case['cost_usd']
    if None in [a,b]:return {'state':'missing_cost'}
    n=case['demand']
    r,s=map(lambda x:Q(str(x)),case['service_rates'])
    floor,cap=Q(str(case['min_service'])),Q(str(case['max_share']))
    limits=case['capacities'] if use_caps and case['capacities'] else [n,n]
    def feasible(x):
        return 0<=x<=cap and 0<=1-x<=cap and x*n<=limits[0] and (1-x)*n<=limits[1] and r*x+s*(1-x)>=floor
    vertices={Q(0),Q(1),cap,1-cap,Q(limits[0],n),1-Q(limits[1],n)}
    if r!=s: vertices.add((floor-s)/(r-s))
    points=sorted(x for x in vertices if feasible(x))
    if not points:return {'state':'infeasible'}
    cost=lambda x:(a*x+b*(1-x))*n
    optimum=min(map(cost,points))
    minimizers=[x for x in points if cost(x)==optimum]
    ints=[x for x in range(n+1) if feasible(Q(x,n))]
    integer_best=min((cost(Q(i,n)) for i in ints),default=None)
    cur=Q(case['current_count_A'],n)
    return {'state':'optimal','optimal_A_share_range':[str(min(minimizers)),str(max(minimizers))],
            'best_period_cost':round(float(optimum),6),'current_cost':int(cost(cur)),
            'current_feasible':feasible(cur),'gross_period_delta':round(float(cost(cur)-optimum),6),
            'integer_counts_A':[i for i in ints if cost(Q(i,n))==integer_best],
            'best_integer_cost':None if integer_best is None else int(integer_best)}
out={}
for x in loadjson('allocation_cases.json')['cases']:
    out[x['id']]={'share_only':solve(x,False)}
    if x['capacities'] is not None: out[x['id']]['with_declared_caps']=solve(x,True)
assert out['LP01']['share_only']['best_period_cost']==1120
assert out['LP02']['share_only']['state']=='infeasible'
assert out['LP03']['with_declared_caps']['integer_counts_A']==[4]
assert out['LP04']['share_only']['integer_counts_A']==[5]
assert out['LP05']['share_only']['state']=='missing_cost'
assert out['LP06']['share_only']['integer_counts_A']==[3,4,5,6,7]
assert out['LP07']['share_only']['gross_period_delta']==0
assert out['LP08']['share_only']['state']=='infeasible'
assert out['LP09']['share_only']['gross_period_delta']==792
assert out['LP10']['with_declared_caps']['gross_period_delta']==0
assert out['LP11']['share_only']['best_integer_cost']==340
assert out['LP12']['share_only']['gross_period_delta']==4
assert out['LP13']['share_only']['integer_counts_A']==[99]
assert out['LP14']['share_only']['gross_period_delta']==-120
write_result({'schema_version':'WP2-1','synthetic':True,'method':'exact feasible vertices and independent integer enumeration','cases':out})
```

### Isolated observations

```python
import subprocess, re, ast, pathlib
v1='D:/django/bizanalytic-v1'
revision='bbd69e964c2750eab62d614c6d93bcdb5cf5eaf5'
def src(path):
    return subprocess.check_output(['git','-C',v1,'show',revision+':'+path]).decode('utf-8-sig').splitlines()
util='bizanalytic/logiflex/utils/'
from pathlib import Path
import csv, json, math
from statistics import mean, median, stdev, quantiles
from fractions import Fraction as Q
from collections import Counter, defaultdict
root=Path('docs/p0-discovery/reference-datasets')
data=root/'datasets'
def loadcsv(name):
    with (data/name).open(newline='',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f,strict=True))
def loadjson(name):
    return json.loads((data/name).read_text(encoding='utf-8-sig'))
def write_result(value):
    print(json.dumps(value,indent=2,allow_nan=False))
import warnings, sys, io, contextlib
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np, pandas as pd
allow={
'local_analytics.py':'normalize_delivery_status clean_data calculate_kpis prepare_carrier_stats prepare_driver_stats prepare_route_stats calculate_ontime_rate',
'report_generator.py':'build_carrier_stats build_driver_stats build_route_stats analyze_in_transit',
'or_models.py':'analyze_lane_profitability analyze_driver_spc detect_cost_anomalies _carrier_allocation_fallback',
'fleet_score.py':'sigmoid_score compute_fleet_score'}
for file,names in allow.items():
    tree=ast.parse('\n'.join(src(util+file)))
    chosen=[d for d in tree.body if isinstance(d,ast.FunctionDef) and d.name in names.split()]
    assert len(chosen)==len(names.split()) and all(not d.decorator_list for d in chosen)
    exec(compile(ast.Module(body=chosen,type_ignores=[]),file,'exec'),globals())
out={'synthetic':True,'revision':revision,'isolated_only':True,'python':sys.version.split()[0],'pandas':pd.__version__,'numpy':np.__version__}
def test(k,fn):
    with warnings.catch_warnings(record=True) as ws,contextlib.redirect_stdout(io.StringIO()):
        warnings.simplefilter('always')
        try: out[k]={'observed':fn()}
        except Exception as ex:out[k]={'exception':type(ex).__name__,'message':str(ex)[:120]}
        if ws: out[k]['warnings']=dict(Counter(w.category.__name__ for w in ws))
def score(df,an=None):
    r=compute_fleet_score(df,an)
    return [r['score'],r['grade'],[v['score'] for v in r['dimensions']],r['improvement_scenario']]
def lanes(d):
    r=analyze_lane_profitability(d)
    return [sum(a['total_spend'] for a in r['lanes']),r['fleet_median_cost_per_mile'],r['total_excess_cost'],r['annual_excess_cost_estimate'],r['data_completeness']]
def spc(d):
    r=analyze_driver_spc(d)
    return [r['fleet_summary'],r['sigma_threshold'],r['out_of_control_drivers'],sum(bool(v['is_out_of_control']) for v in r['drivers']),r['total_estimated_monthly_excess_cost'],r['total_estimated_annual_excess_cost']]
def iqr(d):
    r=detect_cost_anomalies(d)
    return [r['total_anomalies'],r['pct_anomalous'],r['total_overpayment'],r['annual_overpayment_estimate'],[a['shipment_id'] for a in r['anomalies']]]
for n in ['20','200']:
    x=pd.read_csv(data/('shipments_'+n+'.csv'))
    test(n+'_clean',lambda:[len(y) for y in clean_data(x.copy())])
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        d=clean_data(x.copy())[0]
    test(n+'_local',lambda:prepare_carrier_stats(calculate_kpis(d.copy())).to_dict('index'))
    test(n+'_carrier',lambda:build_carrier_stats(d)['fleet_avg_ontime'])
    test(n+'_driver',lambda:build_driver_stats(d)['fleet_avg_ontime'])
    test(n+'_route',lambda:[build_route_stats(d)['fleet_avg_cost_per_mile'],build_route_stats(d)['fleet_median_cost_per_mile']])
    test(n+'_lanes',lambda:lanes(d))
    test(n+'_spc',lambda:spc(d))
    test(n+'_iqr',lambda:iqr(d))
    test(n+'_score',lambda:score(d,{'cost_anomalies':detect_cost_anomalies(d)}))
    test(n+'_no_screen',lambda:score(d))
    test(n+'_report_carriers',lambda:[{k:c[k] for k in ['carrier_name','avg_freight_cost','total_freight_cost','ontime_rate','avg_cost_per_mile','avg_cost_per_pound','cost_cv']} for c in build_carrier_stats(d)['carriers']])
    if n=='20':
        test('legacy_tuple',lambda:calculate_kpis(clean_data(x.copy())))
        test('local_first',lambda:calculate_kpis(d.copy()).iloc[0][['CostPerMile','TotalCostPerMile','CostPerPound','FuelEfficiency','OnTime','Speed','StopsPerDay']].to_dict())
        test('fallback',lambda:_carrier_allocation_fallback(d))
        test('local_route',lambda:prepare_route_stats(calculate_kpis(d.copy())).to_dict('records'))
        test('local_driver',lambda:prepare_driver_stats(calculate_kpis(d.copy())).to_dict('records')[:1])
e=pd.read_csv(data/'exceptions.csv')
def sample(k):return e[e.CaseID==k].copy()
test('fences',lambda:iqr(sample('fences')))
test('drivers',lambda:spc(sample('drivers')))
test('identity',lambda:len(clean_data(sample('identity'))[0]))
test('bad_dates',lambda:len(clean_data(sample('bad_dates'))[0]))
def exposure():
    x,y,z=clean_data(sample('exposure'))
    return [len(x),len(y),len(z),build_carrier_stats(x)['fleet_avg_ontime'],int(x.FreightCost_USD.isna().sum()),analyze_in_transit(y)['total_freight_value']]
test('exposure',exposure)
test('invalid',lambda:[int(len(t)),int(np.isinf(t.TotalCostPerMile).sum()),int(np.isinf(t.Speed).sum())] if (t:=calculate_kpis(clean_data(sample('invalid'))[0])) is not None else None)
v=loadjson('counterexamples.json')['score']
test('status_only',lambda:score(pd.DataFrame({'DeliveryStatus':v['status_only']})))
test('empty_dimensions',lambda:score(pd.DataFrame(v['no_dimensions'])))
test('one_row',lambda:score(pd.DataFrame([v['five_inputs_one_row']])))
print(json.dumps(out,indent=2,allow_nan=False,default=lambda x:x.item()))

```
