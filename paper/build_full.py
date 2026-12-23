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
p=para('Nihal T',WD_ALIGN_PARAGRAPH.CENTER);p.paragraph_format.space_after=Pt(8)
for r in p.runs:r.font.size=Pt(12)
head('Abstract')
para(f"Choosing between client-side rendering (CSR), server-side rendering (SSR), static site generation (SSG), and cache revalidation affects initial content display and freshness. This study implemented these modes in production builds of Next.js and Nuxt using one versioned 48-product API and three matched workloads. After a separate 216-visit pilot, a frozen randomized main plan yielded 480 valid browser visits across two network profiles, two CPU targets, and five repetitions per cell; {invalid_label} {invalid_verb} retained separately. Fast-profile pooled LCP medians (CSR/SSR/SSG/warm ISR or SWR) were {modes('next','fast')} ms in Next.js and {modes('nuxt','fast')} ms in Nuxt; slow-profile medians were {modes('next','slow')} and {modes('nuxt','slow')} ms. A selector trained on 360 visits was evaluated on 120 visits from whole held-out slow-network/CPU-target scenarios. Its median LCP regret against the best eligible mode was {fmt(hold['median_regret_ms'])} ms across six framework–workload groups; {hold['within_20ms_of_best_count']}/6 were within the predeclared 20 ms near-tie band. A fixed SSR baseline had zero median regret, so selector superiority was not shown. Findings describe one local host and synthetic application; server cost, field responsiveness, and external validation remain unmeasured.")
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
head('4. Rendering Results')
para(f"Quality. All 480 planned indices have one valid main visit; {invalid_label} {invalid_verb} retained in the raw archive and described in the audit. There were no missing valid indices or audit errors. One browser version, Git commit, and fixture hash were recorded. The pilot's 216 earlier visits were not combined with these results. Prewarm states and LCP element tags are in the release audit; browser contexts were fresh for every measured visit.")
para(f"Fast network. Across 30 visits per framework and mode (pooling three workloads and two CPU targets), Next.js CSR/SSR/SSG/warm ISR medians were {modes('next','fast')} ms; Nuxt CSR/SSR/SSG/warm SWR medians were {modes('nuxt','fast')} ms. Median matched SSR–CSR differences were {e('next','fast','ssr')} and {e('nuxt','fast','ssr')} ms. Stratified descriptive bootstrap intervals for these differences were {iv('next','fast','ssr')} and {iv('nuxt','fast','ssr')} ms, respectively. Figure 1 shows the 24 fast-profile mode cells, each with n = 5 and observed trial ranges.")
fig('main-lcp-fast-column.png','Fig. 1. Fast-network LCP cell medians and observed ranges; n = 5 per point. The fourth route was prewarmed.')
para(f"Slow network. The corresponding Next.js medians were {modes('next','slow')} ms, and Nuxt medians were {modes('nuxt','slow')} ms (Fig. 2). Median matched SSR–CSR differences were {e('next','slow','ssr')} and {e('nuxt','slow','ssr')} ms, with descriptive bootstrap intervals {iv('next','slow','ssr')} and {iv('nuxt','slow','ssr')} ms. The different framework shells, bundles, and cache mechanisms prevent interpreting a cross-framework gap as a pure rendering-mode effect. Other mode effects and all individual cell values are released in the derived tables.")
fig('main-lcp-slow-column.png','Fig. 2. Slow-network LCP cell medians and observed ranges; n = 5 per point.')
head('5. Freshness and Page Selection')
para('Freshness. In a separate version-change probe, the shared API changed from version 1 to 2. Both SSR content routes returned version 2 while SSG remained at version 1. After the five-second expiry, Next ISR and Nuxt SWR first returned stale version 1 and then refreshed version 2 on later requests. This is one controlled sequence, not a measured distribution of staleness. A 24-trial cart-click readiness probe updated visibly in every trial, but its 25 ms polling interval makes it unsuitable as Interaction to Next Paint or user latency.')
para('Policy protocol. The 360 training visits excluded every slow-network/nominal-CPU-6 scenario; all 120 visits from those scenarios were held out. Catalogue SSG was ineligible because the declared catalogue requires approximately five-second freshness; other workload eligibility, a 20 ms near-tie band, and tie preferences were fixed before main results. For each framework–workload–network combination, training medians selected the eligible mode; the held-out groups were not used for selection. The objective is LCP subject to declared freshness constraints. No server-cost weight was estimated.')
sel='; '.join(f"{fw.title()}: content {selections[f'{fw}/content/slow']}, catalogue {selections[f'{fw}/catalogue/slow']}, interactive {selections[f'{fw}/interactive/slow']}" for fw in ['next','nuxt'])
para(f"Held-out evaluation. Selected slow-network modes were {sel}. Across six held-out framework–workload groups, median regret relative to the measured best eligible mode was {fmt(hold['median_regret_ms'])} ms; {hold['within_20ms_of_best_count']}/6 selected groups fell within 20 ms of that best. Fixed SSR achieved 0 ms median regret, compared with {fmt(hold['fixed_baselines']['isr']['median_regret_ms'])} ms for fixed ISR/SWR and {fmt(hold['fixed_baselines']['csr']['median_regret_ms'])} ms for fixed CSR. Thus this selector did not beat the strongest fixed baseline here. The frozen manual map used SSG content, ISR/SWR catalogue, and CSR interactive. Manual-minus-selected LCP had median {fmt(hold['median_gain_vs_manual_ms'])} ms (descriptive six-group bootstrap interval [{fmt(hold['manual_gain_descriptive_bootstrap_2_5_ms'])}, {fmt(hold['manual_gain_descriptive_bootstrap_97_5_ms'])}] ms). The selector matched the manual map in four groups; its SSG interactive choice was 1136 and 1348 ms faster than manual CSR in Next.js and Nuxt, respectively. These are internal holdout observations on one application, not a field deployment benefit.")
head('6. Threats to Validity')
para('The single host, loopback path, synthetic products, three page types, one mobile viewport, one Chrome build, and five repetitions per cell limit generalization. Browser emulation does not reproduce radio variability or real device processing. The CPU target was not an observed sixfold slowdown. Prewarming reduces but does not erase framework cache-state differences; a cache can expire between prewarm and browser visit. Source data stayed at version 1 during navigation, so the LCP matrix does not measure the cost of source changes. The holdout covers whole scenarios but shares the same host, code, workloads, and collection session with training. It cannot establish external validity. Server CPU/memory, concurrent load, field Core Web Vitals, SEO ranking, accessibility, and hosting/CDN behavior were not measured. The 20 ms near-tie rule is a design choice, not a test of statistical equivalence.')
head('7. Conclusion')
para('This pilot-informed main local study provides auditable four-mode browser measurements in two frameworks, a separate freshness sequence, and an internally held-out page selector evaluated against feasible baselines. The results support only the stated application and conditions. A future study should repeat across independent hosts and real network paths, measure server cost and field interaction, test cache states separately, and validate the selector on new applications before making general deployment recommendations.')
head('References')
refs=[
"[1] S. Kermo and A. Dželihodžić, ‘Comparative Analysis of Server-Side, Client-Side, and Hybrid Rendering Approaches in Modern Web Applications,’ INFOTEH, 2026, doi: 10.1109/INFOTEH68759.2026.11477683.",
"[2] S. Pati and Y. Zaki, ‘Evaluating the Efficacy of Next.js: A Comparative Analysis with React.js on Performance, SEO, and Global Network Equity,’ The Web Conference, 2025, doi: 10.1145/3701716.3715565.",
"[3] T. F. Iskandar, M. Lubis, T. F. Kusumasari, and A. R. Lubis, ‘Comparison between client-side and server-side rendering in the web development,’ IOP Conf. Ser.: Mater. Sci. Eng., vol. 801, 012136, 2020, doi: 10.1088/1757-899X/801/1/012136.",
"[4] Next.js, ‘Incremental Static Regeneration,’ https://nextjs.org/docs/app/guides/incremental-static-regeneration (accessed Dec. 23, 2026).",
"[5] Nuxt, ‘Rendering Modes,’ https://nuxt.com/docs/4.x/guide/concepts/rendering (accessed Dec. 23, 2026)."]
for ref in refs:
 p=para(ref);p.paragraph_format.space_after=Pt(2);p.paragraph_format.keep_together=True

doc.core_properties.title='A Controlled Local Study of Web Rendering Modes and a Held-Out Page Selector'
doc.core_properties.author='Nihal T';doc.core_properties.subject='Controlled local web rendering study and internal holdout'
out=ROOT/'paper/main.docx';doc.save(out);print(out)
