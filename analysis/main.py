#!/usr/bin/env python3
"""Audit the frozen main navigation data and evaluate a whole-scenario holdout."""
import csv
import hashlib
import json
import random
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/main/raw'
OUT = ROOT / 'data/main/derived'
PLAN = json.loads((ROOT / 'config/main-plan.json').read_text())
POLICY = json.loads((ROOT / 'model/main-policy.json').read_text())
assert hashlib.sha256(json.dumps(PLAN['rows'], separators=(',', ':')).encode()).hexdigest() == PLAN['plan_sha256']
assert len(PLAN['rows']) == 480
attempts = []
for path in RAW.glob('*.json'):
    obj = json.loads(path.read_text())
    if obj.get('kind') == 'main_browser_navigation' and obj.get('plan_hash') == PLAN['plan_sha256']:
        attempts.append((path, obj))
records = [(path, obj) for path, obj in attempts if obj['validity'] == 'valid']
invalid_attempts = [(path, obj) for path, obj in attempts if obj['validity'] != 'valid']
indices = [r['plan_index'] for _, r in records]
errors = []
missing = sorted(set(range(480)) - set(indices))
duplicates = sorted(i for i, n in Counter(indices).items() if n > 1)
if missing: errors.append(f'missing indices: {missing}')
if duplicates: errors.append(f'duplicate valid indices: {duplicates}')
commits, browsers, fixtures = set(), set(), set()
lcp_tags = Counter()
prewarm_headers = Counter()
durations = []
for path, r in attempts:
    expected = PLAN['rows'][r['plan_index']]
    for key, actual in [('framework', 'framework'), ('mode', 'mode'), ('workload', 'workload'), ('network', 'network_profile'), ('cpu', 'cpu_slowdown'), ('block_id', 'block_id'), ('scenario_group', 'scenario_group')]:
        if expected[key] != r[actual]: errors.append(f'{path.name}: {actual} mismatch')
    if r['config_sha256'] != PLAN['config_sha256']: errors.append(f'{path.name}: config hash mismatch')
    if r['run_id'] != path.stem: errors.append(f'{path.name}: run id mismatch')
    if r['git_dirty']: errors.append(f'{path.name}: dirty git')
    if r['validity'] == 'valid':
        if r['failure'] or r['document_status'] != 200: errors.append(f'{path.name}: valid flag contradicts failure/status')
        if r['api_data_version_at_start'] != 1 or r['metrics'].get('data_version') != '1': errors.append(f'{path.name}: valid data version mismatch')
        if r['encoded_transfer_bytes'] <= 0: errors.append(f'{path.name}: invalid transfer byte count')
        for metric in ['lcp_ms', 'fcp_ms', 'document_ttfb_ms']:
            value = r['metrics'].get(metric)
            if not isinstance(value, (int, float)) or value <= 0: errors.append(f'{path.name}: bad {metric}')
    elif not r['failure']:
        errors.append(f'{path.name}: invalid attempt lacks failure reason')
    trace = ROOT / r['trace_path']
    if not trace.is_file() or trace.stat().st_size == 0: errors.append(f'{path.name}: missing/empty trace')
    if r['mode'] == 'isr':
        if len(r['prewarm']) != 2 or any(p['status'] != 200 for p in r['prewarm']): errors.append(f'{path.name}: bad prewarm')
        if r['validity'] == 'valid': prewarm_headers[(r['framework'], r['prewarm'][-1]['next_cache'])] += 1
    elif r['prewarm']: errors.append(f'{path.name}: unexpected prewarm')
    commits.add(r['git_commit']); browsers.add(r['browser_version']); fixtures.add(r['api_fixture_sha256'])
    if r['validity'] == 'valid': lcp_tags[(r['framework'], r['mode'], str(r['metrics'].get('lcp_element_tag')))] += 1
    durations.append((datetime.fromisoformat(r['finished_at'].replace('Z','+00:00'))-datetime.fromisoformat(r['started_at'].replace('Z','+00:00'))).total_seconds())
progress = [json.loads(x) for x in (RAW / 'main-progress.jsonl').read_text().splitlines() if x]
if len(progress) != len(attempts): errors.append('progress count does not match raw attempts')
if set(x['index'] for x in progress if x['exit_code'] == 0) != set(range(480)): errors.append('progress lacks a success for every planned index')
if sum(x['exit_code'] != 0 for x in progress) != len(invalid_attempts): errors.append('failed progress count does not match invalid raw attempts')
progress_ids = [json.loads(x['output'])['run_id'] for x in progress]
raw_ids = [r['run_id'] for _, r in attempts]
if Counter(progress_ids) != Counter(raw_ids): errors.append('progress run IDs do not match raw attempts')
manifest = list(csv.DictReader((RAW / 'manifest.csv').open()))
if Counter(row['run_id'] for row in manifest) != Counter(raw_ids): errors.append('manifest run IDs do not match raw attempts')
if len(commits) != 1: errors.append(f'multiple commits: {commits}')
if len(browsers) != 1: errors.append(f'multiple browser versions: {browsers}')
if len(fixtures) != 1: errors.append(f'multiple fixtures: {fixtures}')
OUT.mkdir(parents=True, exist_ok=True)
quality = {'kind': 'main_local_study_quality', 'plan_sha256': PLAN['plan_sha256'], 'planned': 480, 'attempts': len(attempts), 'found': len(records), 'valid': len(records), 'invalid_attempts': [{'run_id':r['run_id'],'plan_index':r['plan_index'],'failure':r['failure']} for _,r in sorted(invalid_attempts,key=lambda item:item[1]['plan_index'])], 'missing': missing, 'duplicates': duplicates, 'errors': errors, 'git_commits': sorted(commits), 'browser_versions': sorted(browsers), 'fixture_hashes': sorted(fixtures), 'total_trial_duration_seconds':round(sum(durations),2), 'median_trial_duration_seconds':round(statistics.median(durations),2) if durations else None, 'lcp_element_tags': [{'framework':a,'mode':b,'tag':c,'n':n} for (a,b,c),n in sorted(lcp_tags.items())], 'isr_prewarm_final_headers': [{'framework':a,'next_cache':b,'n':n} for (a,b),n in sorted(prewarm_headers.items(), key=lambda x:str(x[0]))]}
(OUT / 'main-quality.json').write_text(json.dumps(quality,indent=2)+'\n')
print(json.dumps({k:quality[k] for k in ['planned','attempts','found','valid','invalid_attempts','missing','duplicates','errors']}))
if errors: raise SystemExit('Main study audit failed')
rows = [r for _,r in records]
groups = defaultdict(list)
blocks = defaultdict(dict)
for r in rows:
    key=(r['framework'],r['mode'],r['workload'],r['network_profile'],r['cpu_slowdown'])
    groups[key].append(r)
    bkey=(r['framework'],r['workload'],r['network_profile'],r['cpu_slowdown'],r['block_id'])
    blocks[bkey][r['mode']]=r
with (OUT/'main-summary.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['framework','mode','workload','network','cpu_target','n','lcp_median_ms','lcp_min_ms','lcp_max_ms','fcp_median_ms','ttfb_median_ms','transfer_median_bytes','cls_median'])
    for key,rs in sorted(groups.items()):
        assert len(rs)==5,(key,len(rs))
        metric=lambda name:[r['metrics'][name] for r in rs]
        lcp=metric('lcp_ms')
        w.writerow([*key,5,statistics.median(lcp),min(lcp),max(lcp),statistics.median(metric('fcp_ms')),statistics.median(metric('document_ttfb_ms')),statistics.median(r['encoded_transfer_bytes'] for r in rs),statistics.median(metric('cls'))])
with (OUT/'main-pairs.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['framework','workload','network','cpu_target','block_id','csr_lcp_ms','ssr_lcp_ms','ssg_lcp_ms','isr_lcp_ms','ssr_minus_csr_ms','ssg_minus_csr_ms','isr_minus_csr_ms'])
    for key,modes in sorted(blocks.items()):
        assert set(modes)=={'csr','ssr','ssg','isr'},key
        vals={mode:modes[mode]['metrics']['lcp_ms'] for mode in modes}
        w.writerow([*key,*[vals[m] for m in ['csr','ssr','ssg','isr']],*[vals[m]-vals['csr'] for m in ['ssr','ssg','isr']]])
assert len(groups)==96 and len(blocks)==120
cell_medians={key:statistics.median(r['metrics']['lcp_ms'] for r in rs) for key,rs in groups.items()}
order=[]
for quartile in range(4):
    residuals=[]
    for r in rows:
        if quartile*120 <= r['plan_index'] < (quartile+1)*120:
            key=(r['framework'],r['mode'],r['workload'],r['network_profile'],r['cpu_slowdown'])
            residuals.append(r['metrics']['lcp_ms']-cell_medians[key])
    assert len(residuals)==120
    order.append({'quartile':quartile+1,'n':120,'median_cell_centered_lcp_ms':statistics.median(residuals),'mean_cell_centered_lcp_ms':round(statistics.mean(residuals),2)})
(OUT/'main-order-check.json').write_text(json.dumps({'chronological_quartiles':order,'interpretation':'coarse cell-centered drift check, not a temporal-dependence model'},indent=2)+'\n')
with (OUT/'main-network-median.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['framework','mode','network','n','lcp_median_ms','lcp_min_ms','lcp_max_ms'])
    for framework in ['next','nuxt']:
        for network in ['fast','slow']:
            for mode in ['csr','ssr','ssg','isr']:
                values=[r['metrics']['lcp_ms'] for r in rows if r['framework']==framework and r['network_profile']==network and r['mode']==mode]
                assert len(values)==30
                w.writerow([framework,mode,network,len(values),statistics.median(values),min(values),max(values)])
with (OUT/'main-effects.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['framework','network','comparison','paired_blocks','median_difference_ms','negative_count','zero_count','positive_count'])
    for framework in ['next','nuxt']:
        for network in ['fast','slow']:
            for mode in ['ssr','ssg','isr']:
                diffs=[modes[mode]['metrics']['lcp_ms']-modes['csr']['metrics']['lcp_ms'] for key,modes in blocks.items() if key[0]==framework and key[2]==network]
                assert len(diffs)==30
                w.writerow([framework,network,mode,len(diffs),statistics.median(diffs),sum(x<0 for x in diffs),sum(x==0 for x in diffs),sum(x>0 for x in diffs)])
rng_effects=random.Random(202612232)
with (OUT/'main-effect-bootstrap.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['framework','network','comparison','paired_blocks','median_difference_ms','bootstrap_2_5_ms','bootstrap_97_5_ms','resamples','interpretation'])
    for framework in ['next','nuxt']:
        for network in ['fast','slow']:
            for mode in ['ssr','ssg','isr']:
                strata=defaultdict(list)
                for key,modes in blocks.items():
                    if key[0]==framework and key[2]==network:
                        strata[(key[1],key[3])].append(modes[mode]['metrics']['lcp_ms']-modes['csr']['metrics']['lcp_ms'])
                assert len(strata)==6 and all(len(v)==5 for v in strata.values())
                observed=[x for values in strata.values() for x in values]
                boot=[]
                for _ in range(5000):
                    sample=[rng_effects.choice(values) for values in strata.values() for _ in range(5)]
                    boot.append(statistics.median(sample))
                boot.sort()
                w.writerow([framework,network,mode,30,statistics.median(observed),boot[124],boot[4874],5000,'fixed_scenario_descriptive_not_population_CI'])
holdout=set(POLICY['holdout_groups'])
train=[r for r in rows if r['scenario_group'] not in holdout]
test=[r for r in rows if r['scenario_group'] in holdout]
assert len(train)==360 and len(test)==120
training_scores={};selections={}
for framework in ['next','nuxt']:
    for workload in ['content','catalogue','interactive']:
        for network in ['fast','slow']:
            score={}
            for mode in POLICY['eligible_modes'][workload]:
                samples=[r['metrics']['lcp_ms'] for r in train if r['framework']==framework and r['workload']==workload and r['network_profile']==network and r['mode']==mode]
                assert len(samples) in (5,10),(framework,workload,network,mode,len(samples))
                score[mode]={'n':len(samples),'median_lcp_ms':statistics.median(samples)}
            best=min(item['median_lcp_ms'] for item in score.values())
            near=[mode for mode,item in score.items() if item['median_lcp_ms']<=best+POLICY['near_tie_ms']]
            selected=next(mode for mode in POLICY['tie_preference'][workload] if mode in near)
            k=f'{framework}/{workload}/{network}'
            training_scores[k]=score;selections[k]=selected
assert len(training_scores)==12
(OUT/'selector-training.json').write_text(json.dumps({'plan_sha256':PLAN['plan_sha256'],'policy_sha256':hashlib.sha256((ROOT/'model/main-policy.json').read_bytes()).hexdigest(),'train_n':len(train),'test_n':len(test),'training_scores':training_scores,'selections':selections},indent=2)+'\n')
results=[]
for framework in ['next','nuxt']:
    for workload in ['content','catalogue','interactive']:
        group=f'{workload}-slow-cpu6'
        values={}
        for mode in POLICY['eligible_modes'][workload]:
            rr=[r['metrics']['lcp_ms'] for r in test if r['framework']==framework and r['workload']==workload and r['mode']==mode]
            assert len(rr)==5,(framework,workload,mode,len(rr))
            values[mode]=statistics.median(rr)
        selected=selections[f'{framework}/{workload}/slow']
        manual=POLICY['manual_baseline'][workload]
        best=min(values.values())
        results.append({'framework':framework,'workload':workload,'scenario_group':group,'selected_mode':selected,'selected_lcp_ms':values[selected],'manual_mode':manual,'manual_lcp_ms':values[manual],'best_eligible_lcp_ms':best,'regret_ms':values[selected]-best,'gain_vs_manual_ms':values[manual]-values[selected],'within_20ms_of_best':values[selected]<=best+20,'eligible_scores':values})
with (OUT/'holdout-policy.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['framework','workload','scenario_group','selected_mode','selected_lcp_ms','manual_mode','manual_lcp_ms','best_eligible_lcp_ms','regret_ms','gain_vs_manual_ms','within_20ms_of_best'])
    for x in results:w.writerow([x[k] for k in ['framework','workload','scenario_group','selected_mode','selected_lcp_ms','manual_mode','manual_lcp_ms','best_eligible_lcp_ms','regret_ms','gain_vs_manual_ms','within_20ms_of_best']])
fixed={}
for mode in POLICY['fixed_baselines']:
    values=[]
    for x in results:
        if mode in x['eligible_scores']: values.append(x['eligible_scores'][mode]-x['best_eligible_lcp_ms'])
    fixed[mode]={'groups':len(values),'median_regret_ms':statistics.median(values),'mean_regret_ms':statistics.mean(values)}
rng=random.Random(202612231)
regrets=[x['regret_ms'] for x in results]
gains=[x['gain_vs_manual_ms'] for x in results]
boots=[]
for _ in range(5000):boots.append(statistics.median(rng.choice(gains) for _ in gains))
boots.sort()
summary={'kind':'internal_whole_scenario_holdout','train_visits':len(train),'heldout_visits':len(test),'heldout_groups':len(results),'median_regret_ms':statistics.median(regrets),'mean_regret_ms':statistics.mean(regrets),'within_20ms_of_best_count':sum(x['within_20ms_of_best'] for x in results),'median_gain_vs_manual_ms':statistics.median(gains),'manual_gain_descriptive_bootstrap_2_5_ms':boots[124],'manual_gain_descriptive_bootstrap_97_5_ms':boots[4874],'manual_bootstrap_note':'six fixed held-out framework/workload groups; descriptive group resample only','fixed_baselines':fixed,'group_results':results}
(OUT/'holdout-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:summary[k] for k in ['train_visits','heldout_visits','heldout_groups','median_regret_ms','within_20ms_of_best_count','median_gain_vs_manual_ms','fixed_baselines']}))
