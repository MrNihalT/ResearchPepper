#!/usr/bin/env python3
"""Build the full local empirical paper from audited main-study outputs."""
import csv
import json
from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'data/main/derived'
quality=json.loads((D/'main-quality.json').read_text())
hold=json.loads((D/'holdout-summary.json').read_text())
assert quality['valid']==480 and not quality['errors'] and hold['heldout_visits']==120
invalid_label=f"{len(quality['invalid_attempts'])} invalid attempt"+("s" if len(quality['invalid_attempts'])!=1 else "")
invalid_verb="was" if len(quality['invalid_attempts'])==1 else "were"
network={(r['framework'],r['network'],r['mode']):r for r in csv.DictReader((D/'main-network-median.csv').open())}
effects={(r['framework'],r['network'],r['comparison']):r for r in csv.DictReader((D/'main-effects.csv').open())}
intervals={(r['framework'],r['network'],r['comparison']):r for r in csv.DictReader((D/'main-effect-bootstrap.csv').open())}
selections=json.loads((D/'selector-training.json').read_text())['selections']
SUP=ROOT/'data/supplement'
lh_rows=list(csv.DictReader((SUP/'lighthouse/derived/cells.csv').open()))
load_rows=list(csv.DictReader((SUP/'load/derived/cells.csv').open()))
interaction_rows=list(csv.DictReader((SUP/'interaction/v2/derived/cells.csv').open()))
real_rows=list(csv.DictReader((SUP/'realdata/derived/comparison.csv').open()))
backend_rows=list(csv.DictReader((SUP/'backend/derived/deltas.csv').open()))
for audit_path in [SUP/'lighthouse/derived/audit.json',SUP/'load/derived/audit.json',SUP/'interaction/v2/derived/audit.json',SUP/'realdata/derived/audit.json',SUP/'backend/derived/audit.json']:
    audit=json.loads(audit_path.read_text());assert not audit.get('errors') and not audit.get('failures'),audit_path
assert len(lh_rows)==24 and len(load_rows)==24 and len(interaction_rows)==32 and len(real_rows)==32 and len(backend_rows)==8
def cell(rows,**keys):return next(r for r in rows if all(str(r[k])==str(v) for k,v in keys.items()))
def rounded(rows,field,**keys):return round(float(cell(rows,**keys)[field]))
def real_abs_delta():
    import statistics
    return round(statistics.median(abs(float(r['real_minus_synthetic_lcp_ms'])) for r in real_rows))
def n(fw,net,mode):return int(float(network[(fw,net,mode)]['lcp_median_ms']))
def e(fw,net,mode):return int(float(effects[(fw,net,mode)]['median_difference_ms']))
def iv(fw,net,mode):
 r=intervals[(fw,net,mode)];return f"[{int(float(r['bootstrap_2_5_ms']))}, {int(float(r['bootstrap_97_5_ms']))}]"
def modes(fw,net):return '/'.join(str(n(fw,net,m)) for m in ['csr','ssr','ssg','isr'])
def fmt(v):return f'{v:g}'

doc=Document();sec=doc.sections[0]
sec.page_width,sec.page_height=Inches(8.27),Inches(11.69)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1.25)
s=doc.styles['Normal'];s.font.name='Times New Roman';s.font.size=Pt(11);s.paragraph_format.line_spacing=1;s.paragraph_format.space_after=Pt(4)
def para(t='',align=None):
 p=doc.add_paragraph(style='Normal');p.add_run(t)
 if align is not None:p.alignment=align
 return p
def head(t):
 p=doc.add_paragraph(style='Normal');p.paragraph_format.space_before=Pt(7);p.paragraph_format.space_after=Pt(2);p.paragraph_format.keep_with_next=True;p.add_run(t).bold=True;return p
def fig(name,caption):
 p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(1);p.paragraph_format.keep_with_next=True;p.add_run().add_picture(str(ROOT/'figures'/name),width=Inches(2.58))
 c=para(caption);c.paragraph_format.space_after=Pt(5)
 for r in c.runs:r.font.size=Pt(9)
p=para('A Controlled Local Study of Web Rendering Modes and a Held-Out Page Selector',WD_ALIGN_PARAGRAPH.CENTER);p.paragraph_format.space_after=Pt(5)
for r in p.runs:r.font.size=Pt(14);r.bold=True
p=para('Nihal T',WD_ALIGN_PARAGRAPH.CENTER);p.paragraph_format.space_after=Pt(2)
for r in p.runs:r.font.size=Pt(12)
p=para('Independent Researcher',WD_ALIGN_PARAGRAPH.CENTER);p.paragraph_format.space_after=Pt(7)
for r in p.runs:r.font.size=Pt(10)
head('Abstract')
para(f"Choosing among client-side rendering (CSR), server-side rendering (SSR), static generation (SSG), and cache revalidation affects display and freshness. We implemented these routes in Next.js and Nuxt with a shared versioned API and three matched workloads. After a separate pilot, a frozen main plan yielded 480 valid browser visits across two network and two CPU targets, five repeats per cell; {invalid_label} {invalid_verb} retained. Fast-profile pooled LCP medians (CSR/SSR/SSG/warm ISR or SWR) were {modes('next','fast')} ms in Next.js and {modes('nuxt','fast')} ms in Nuxt; slow-profile medians were {modes('next','slow')} and {modes('nuxt','slow')} ms. A page selector trained on 360 visits had {fmt(hold['median_regret_ms'])} ms median regret in 120 whole-scenario held-out visits, but fixed SSR had zero median regret; selector superiority was not shown. Separate, later local checks measured Lighthouse navigation, scripted clicks, HTTP load, backend delay, and a public-data product snapshot. They support a bounded path explanation but do not establish field or external deployment performance. All results come from one host; cache semantics and server-cost sampling limit generalization.")
para('Keywords: web rendering; CSR; SSR; SSG; ISR; LCP; held-out validation')
body=doc.add_section(WD_SECTION_START.CONTINUOUS);body.top_margin=body.bottom_margin=body.left_margin=body.right_margin=Inches(1.25)
cols=body._sectPr.xpath('./w:cols')[0];cols.set(qn('w:num'),'2');cols.set(qn('w:space'),'360')
head('1. Introduction')
para('Modern web applications can produce useful HTML in the browser, on each server request, at build time, or through a revalidating cache. These choices trade initial display against freshness and computation placement. Earlier comparisons of client and server rendering differ in framework, backend, or workload [1]–[3]. The supplied abstract called for a cross-framework, context-aware comparison. This paper presents a controlled local implementation and a modest internally held-out page selector. It does not imply that one mode is globally best.')
para('RQ1 asks how four verified routes change browser Largest Contentful Paint (LCP) under network and CPU emulation. RQ2 asks how source changes appear through SSR, SSG, and revalidating caches. RQ3 asks whether a page selector trained without the reserved scenarios can approach the measured best eligible LCP and how it compares with a fixed manual page map. The pilot shaped this main protocol, so the main study is pilot-informed even though its observations are new.')
head('2. Related Work')
para('Kermo and Dželihodžić compared CSR, SSR, and a hybrid event-booking application with a common backend [1]. Pati and Zaki assessed Next.js and React across network/CPU settings and discussed SEO [2]. Iskandar et al. compared client and server rendering in a simpler task [3]. The targeted review did not find the same within-framework four-route, three-workload matrix plus cache-state evidence and whole-scenario policy holdout; it is not an exhaustive novelty claim. Next.js ISR and Nuxt Node-server stale-while-revalidate (SWR) semantics were implemented with their official documentation [4], [5].')
head('3. System and Experimental Design')
para('Application. A Node API generated a stable, versioned 48-product catalogue and article. Next.js and Nuxt production applications exposed content, catalogue, and interactive/cart routes in CSR, SSR, SSG, and an ISR/SWR route. The same product text, visible card counts, CSS source, and user flows were verified; framework shells and byte sizes still differ. The personal cart remains client-side in every mode. The API and both frontends ran on one macOS arm64 host over loopback, with no CDN.')
para('Mode semantics. CSR builds meaningful content in the browser; SSR returns it in request-time HTML; SSG uses build-time HTML. Next.js ISR was prebuilt, while Nuxt local SWR generated on its first request. Those cold states are not equivalent. For main navigation visits, both revalidating routes received two direct HTTP prewarm reads immediately before a fresh-context browser visit. Prewarm headers and responses were retained. This is a comparison of requested warm-cache states; the separate version-change probe tests freshness and is not pooled with navigation.')
para('Pre-outcome plan. A new 480-row order was committed before main collection: two frameworks × four modes × three workloads × fast/slow network targets × nominal CPU 1×/6× × five repetitions. Framework and mode order was randomized within workload–network–CPU–repetition blocks. The viewport was 390 × 844. A 256 KiB calibration transfer took about 258 ms (fast) and 1615 ms (slow); the nominal 6× CPU setting yielded about 3× slowdown on a calibration loop. These are browser-emulation targets, not real mobile devices.')
para('Instrumentation and audit. Chrome/Playwright recorded PerformanceObserver LCP and element tag/text, FCP, CLS, navigation TTFB, encoded transfer bytes, status, Git commit, browser version, fixture hash, API version, and a trace per visit. Validity required a 200 document, positive paint/TTFB values, matching source version 1, nonempty trace, prewarm records for ISR/SWR, and exact plan metadata. Five observations form each of 96 mode cells. Within a framework, three non-CSR modes are compared with CSR inside 120 matched four-mode blocks. The analysis reports medians, observed ranges, and stratified 5000-resample paired-block intervals. No p-value or population claim is drawn from the local scenario set.')
para('Supplementary design. After main outcomes were known, separate protocols were frozen before each additional dataset: 72 Lighthouse mobile-simulation navigations [7], 160 real pointer clicks under the main profiles, 24 k6 HTTP-load cells at 1/5/20 virtual users [8], 96 visits with a historical UCI product snapshot [6], and 80 Next.js visits with a 200 ms API-delay proxy. These are descriptive post-main checks, not a new blind validation set. Raw reports, traces, source hashes, code and per-cell tables are released separately.')
head('4. Rendering Results')
para(f"Quality. All 480 planned indices have one valid main visit; {invalid_label} {invalid_verb} retained in the raw archive and described in the audit. There were no missing valid indices or audit errors. One browser version, Git commit, and fixture hash were recorded. The pilot's 216 earlier visits were not combined with these results. Prewarm states and LCP element tags are in the release audit; browser contexts were fresh for every measured visit.")
para(f"Fast network. Across 30 visits per framework and mode (pooling three workloads and two CPU targets), Next.js CSR/SSR/SSG/warm ISR medians were {modes('next','fast')} ms; Nuxt CSR/SSR/SSG/warm SWR medians were {modes('nuxt','fast')} ms. Median matched SSR–CSR differences were {e('next','fast','ssr')} and {e('nuxt','fast','ssr')} ms. Stratified descriptive bootstrap intervals for these differences were {iv('next','fast','ssr')} and {iv('nuxt','fast','ssr')} ms, respectively. Figure 1 shows the 24 fast-profile mode cells, each with n = 5 and observed trial ranges.")
fig('main-lcp-fast-column.png','Fig. 1. Fast-network LCP cell medians and observed ranges; n = 5 per point. The fourth route was prewarmed.')
para(f"Slow network. The corresponding Next.js medians were {modes('next','slow')} ms, and Nuxt medians were {modes('nuxt','slow')} ms (Fig. 2). Median matched SSR–CSR differences were {e('next','slow','ssr')} and {e('nuxt','slow','ssr')} ms, with descriptive bootstrap intervals {iv('next','slow','ssr')} and {iv('nuxt','slow','ssr')} ms. The different framework shells, bundles, and cache mechanisms prevent interpreting a cross-framework gap as a pure rendering-mode effect. Other mode effects and all individual cell values are released in the derived tables.")
fig('main-lcp-slow-column.png','Fig. 2. Slow-network LCP cell medians and observed ranges; n = 5 per point.')
head('5. Freshness and Page Selection')
para('Freshness. In a separate version-change probe, the shared API changed from version 1 to 2. Both SSR content routes returned version 2 while SSG remained at version 1. After the five-second expiry, Next ISR and Nuxt SWR first returned stale version 1 and then refreshed version 2 on later requests. This is one controlled sequence, not a measured distribution of staleness. The earlier 24-trial polling-based cart probe was superseded by the separate scripted-click study below; neither is field Interaction to Next Paint (INP).')
para('Policy protocol. The 360 training visits excluded every slow-network/nominal-CPU-6 scenario; all 120 visits from those scenarios were held out. Catalogue SSG was ineligible because the declared catalogue requires approximately five-second freshness; other workload eligibility, a 20 ms near-tie band, and tie preferences were fixed before main results. For each framework–workload–network combination, training medians selected the eligible mode; the held-out groups were not used for selection. The objective is LCP subject to declared freshness constraints. No server-cost weight was estimated.')
sel='; '.join(f"{fw.title()}: content {selections[f'{fw}/content/slow']}, catalogue {selections[f'{fw}/catalogue/slow']}, interactive {selections[f'{fw}/interactive/slow']}" for fw in ['next','nuxt'])
para(f"Held-out evaluation. Selected slow-network modes were {sel}. Across six held-out framework–workload groups, median regret relative to the measured best eligible mode was {fmt(hold['median_regret_ms'])} ms; {hold['within_20ms_of_best_count']}/6 selected groups fell within 20 ms of that best. Fixed SSR achieved 0 ms median regret, compared with {fmt(hold['fixed_baselines']['isr']['median_regret_ms'])} ms for fixed ISR/SWR and {fmt(hold['fixed_baselines']['csr']['median_regret_ms'])} ms for fixed CSR. Thus this selector did not beat the strongest fixed baseline here. The frozen manual map used SSG content, ISR/SWR catalogue, and CSR interactive. Manual-minus-selected LCP had median {fmt(hold['median_gain_vs_manual_ms'])} ms (descriptive six-group bootstrap interval [{fmt(hold['manual_gain_descriptive_bootstrap_2_5_ms'])}, {fmt(hold['manual_gain_descriptive_bootstrap_97_5_ms'])}] ms). The selector matched the manual map in four groups; its SSG interactive choice was 1136 and 1348 ms faster than manual CSR in Next.js and Nuxt, respectively. These are internal holdout observations on one application, not a field deployment benefit.")
head('6. Supplementary Results')
para(f"Independent navigation instrument and data content. Lighthouse's simulated mobile profile [7] gave content-page LCP medians of {rounded(lh_rows,'lcp_ms_median',framework='next',mode='csr',workload='content')}/{rounded(lh_rows,'lcp_ms_median',framework='next',mode='ssr',workload='content')} ms for Next CSR/SSR; Nuxt's were {rounded(lh_rows,'lcp_ms_median',framework='nuxt',mode='csr',workload='content')}/{rounded(lh_rows,'lcp_ms_median',framework='nuxt',mode='ssr',workload='content')} ms. All 72 reports completed, but Lighthouse simulation differs from the main CDP profile and is not pooled with it. A separate 96-visit study replaced catalogue text/prices with a documented 48-product UCI Online Retail snapshot [6]. Across 32 matched cells, the median absolute LCP-median difference from synthetic data was {real_abs_delta()} ms; CSR remained slower than the best non-CSR mode in eight local scenario groups. Small SSR/SSG/warm-cache near ties changed order. This historical convenience sample is not external validation.")
para(f"HTTP load. In 24 k6 cells [8], the 30-second measured windows contained 29,995 requests with no HTTP failure. At 20 virtual users, p95 document duration was {float(cell(load_rows,framework='next',mode='ssr',vus=20)['http_duration_p95_ms']):.1f}/{float(cell(load_rows,framework='next',mode='ssg',vus=20)['http_duration_p95_ms']):.1f} ms for Next SSR/SSG and {float(cell(load_rows,framework='nuxt',mode='ssr',vus=20)['http_duration_p95_ms']):.1f}/{float(cell(load_rows,framework='nuxt',mode='ssg',vus=20)['http_duration_p95_ms']):.1f} ms for Nuxt SSR/SSG. Process CPU/RSS samples are released. This is one short HTTP run per cell with generator and servers sharing a host; it measures neither browser LCP nor maximum server capacity.")
ic1=cell(interaction_rows,framework='next',mode='csr',network='fast',cpu_target=1);ic6=cell(interaction_rows,framework='next',mode='csr',network='fast',cpu_target=6)
para(f"Interaction. The corrected 160-trial pointer-click study measured a custom post-paint opportunity proxy after the cart-count DOM change. In Next CSR/fast network, its cell median was {ic1['paint_proxy_median_ms']}/{ic6['paint_proxy_median_ms']} ms under nominal CPU1/6, while DOM-change medians were {ic1['dom_update_median_ms']}/{ic6['dom_update_median_ms']} ms. The proxy's shorter result under slower CPU despite longer DOM handling shows frame-scheduling sensitivity. It is not field INP or a reliable device-ranking outcome; the earlier 21 DOM-only pilot attempts were preserved and excluded.")
bc=cell(backend_rows,mode='csr',workload='catalogue');bi=cell(backend_rows,mode='csr',workload='interactive');sc=cell(backend_rows,mode='ssr',workload='catalogue');si=cell(backend_rows,mode='ssr',workload='interactive')
para(f"Backend path. In 80 Next.js visits with a configured 200 ms API proxy, observed CSR LCP medians rose {bc['added_lcp_ms']}/{bi['added_lcp_ms']} ms for catalogue/interactive while document TTFB was unchanged. SSR LCP rose {sc['added_lcp_ms']}/{si['added_lcp_ms']} ms and document TTFB about 169 ms. SSG and prewarmed ISR LCP changes were 0–12 ms. Thus this local delay moved into CSR's client fetch or SSR's document path, while cached output mostly avoided it; no Nuxt or CDN delay response was tested.")
head('7. Threats to Validity')
para('One macOS host, loopback paths, three simple workloads, one viewport and browser build limit generalization. The main CPU 6× target gave about a 3× calibration-loop slowdown; emulation is not a real device or internet path. Prewarming does not erase Next ISR/Nuxt Node SWR differences, and the single freshness cycle cannot estimate staleness distributions. The whole-scenario policy holdout shares the same host and application as training and cannot establish external validity. Later supplements were planned after main outcomes; Lighthouse uses a different simulation, k6 load cells have one short run and fixed order, and the UCI product sample is historical with artificial categories. CPU/RSS samples do not give isolated per-request server cost. The interaction proxy is frame-scheduling sensitive and not field INP. SEO ranking, accessibility, CDN behavior and real users were not measured. The 20 ms near-tie rule is a design choice, not statistical equivalence.')
head('8. Conclusion')
para('This pilot-informed local study provides auditable browser measurements for four routes in two frameworks, a focused freshness sequence, and an internally held-out page selector. The selector approached the best eligible LCP in its six held-out groups but did not beat fixed SSR. Later load, Lighthouse, click, backend-delay and historical-product checks explain specific local paths without establishing deployment benefit. Independent hosts, real network paths, richer applications, repeated load trials, field interaction and a new external policy test are needed before general recommendations.')
head('References')
refs=[
"[1] S. Kermo and A. Dželihodžić, ‘Comparative Analysis of Server-Side, Client-Side, and Hybrid Rendering Approaches in Modern Web Applications,’ INFOTEH, 2026, doi: 10.1109/INFOTEH68759.2026.11477683.",
"[2] S. Pati and Y. Zaki, ‘Evaluating the Efficacy of Next.js: A Comparative Analysis with React.js on Performance, SEO, and Global Network Equity,’ The Web Conference, 2025, doi: 10.1145/3701716.3715565.",
"[3] T. F. Iskandar, M. Lubis, T. F. Kusumasari, and A. R. Lubis, ‘Comparison between client-side and server-side rendering in the web development,’ IOP Conf. Ser.: Mater. Sci. Eng., vol. 801, 012136, 2020, doi: 10.1088/1757-899X/801/1/012136.",
"[4] Next.js, ‘Incremental Static Regeneration,’ https://nextjs.org/docs/app/guides/incremental-static-regeneration (accessed Dec. 23, 2026).",
"[5] Nuxt, ‘Rendering Modes,’ https://nuxt.com/docs/4.x/guide/concepts/rendering (accessed Dec. 23, 2026).",
"[6] D. Chen, ‘Online Retail,’ UCI Machine Learning Repository, 2015, doi: 10.24432/C5BW33, CC BY 4.0.",
"[7] GoogleChrome, ‘Lighthouse: Throttling,’ https://github.com/GoogleChrome/lighthouse/blob/main/docs/throttling.md (accessed Dec. 23, 2026).",
"[8] Grafana Labs, ‘k6 Metrics,’ https://grafana.com/docs/k6/latest/using-k6/metrics/reference/ (accessed Dec. 23, 2026)."]
for ref in refs:
 p=para(ref);p.paragraph_format.space_after=Pt(2);p.paragraph_format.keep_together=True

doc.core_properties.title='A Controlled Local Study of Web Rendering Modes and a Held-Out Page Selector'
doc.core_properties.author='Nihal T';doc.core_properties.subject='Controlled local web rendering study and internal holdout'
out=ROOT/'paper/main.docx';doc.save(out);print(out)
