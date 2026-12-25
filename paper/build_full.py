#!/usr/bin/env python3
"""Build the full local empirical paper (DOCX) from audited derived outputs.

Uses python-docx when available, otherwise rewrites word/document.xml inside an
existing verified DOCX template using Python's standard library so the script
remains runnable offline without third-party dependencies.
"""
import csv
import json
import shutil
import statistics
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / 'data/main/derived'
quality = json.loads((D / 'main-quality.json').read_text())
hold = json.loads((D / 'holdout-summary.json').read_text())
assert quality['valid'] == 480 and not quality['errors'] and hold['heldout_visits'] == 120

invalid_count = len(quality['invalid_attempts'])
invalid_label = f"{invalid_count} invalid attempt" + ("s" if invalid_count != 1 else "")
invalid_verb = "was" if invalid_count == 1 else "were"

network = {(r['framework'], r['network'], r['mode']): r for r in csv.DictReader((D / 'main-network-median.csv').open())}
effects = {(r['framework'], r['network'], r['comparison']): r for r in csv.DictReader((D / 'main-effects.csv').open())}
intervals = {(r['framework'], r['network'], r['comparison']): r for r in csv.DictReader((D / 'main-effect-bootstrap.csv').open())}
selections = json.loads((D / 'selector-training.json').read_text())['selections']

SUP = ROOT / 'data/supplement'
lh_rows = list(csv.DictReader((SUP / 'lighthouse/derived/cells.csv').open()))
load_rows = list(csv.DictReader((SUP / 'load/derived/cells.csv').open()))
interaction_rows = list(csv.DictReader((SUP / 'interaction/v2/derived/cells.csv').open()))
real_rows = list(csv.DictReader((SUP / 'realdata/derived/comparison.csv').open()))
backend_rows = list(csv.DictReader((SUP / 'backend/derived/deltas.csv').open()))

for audit_path in [
    SUP / 'lighthouse/derived/audit.json',
    SUP / 'load/derived/audit.json',
    SUP / 'interaction/v2/derived/audit.json',
    SUP / 'realdata/derived/audit.json',
    SUP / 'backend/derived/audit.json',
]:
    audit = json.loads(audit_path.read_text())
    assert not audit.get('errors') and not audit.get('failures'), audit_path
assert len(lh_rows) == 24 and len(load_rows) == 24 and len(interaction_rows) == 32 and len(real_rows) == 32 and len(backend_rows) == 8


def cell(rows, **keys):
    return next(r for r in rows if all(str(r[k]) == str(v) for k, v in keys.items()))


def rounded(rows, field, **keys):
    return round(float(cell(rows, **keys)[field]))


def real_abs_delta():
    return round(statistics.median(abs(float(r['real_minus_synthetic_lcp_ms'])) for r in real_rows))


def n(fw, net, mode):
    return int(float(network[(fw, net, mode)]['lcp_median_ms']))


def e(fw, net, mode):
    return int(float(effects[(fw, net, mode)]['median_difference_ms']))


def iv(fw, net, mode):
    r = intervals[(fw, net, mode)]
    return f"[{int(float(r['bootstrap_2_5_ms']))}, {int(float(r['bootstrap_97_5_ms']))}]"


def modes(fw, net):
    return '/'.join(str(n(fw, net, m)) for m in ['csr', 'ssr', 'ssg', 'isr'])


def fmt(v):
    return f'{v:g}'


TITLE = 'A Controlled Local Study of Web Rendering Modes and a Held-Out Page Selector'
AUTHOR = 'Nihal T'
AFFILIATION = 'Independent Researcher'

sel = '; '.join(
    f"{fw.title()}: content {selections[f'{fw}/content/slow']}, "
    f"catalogue {selections[f'{fw}/catalogue/slow']}, "
    f"interactive {selections[f'{fw}/interactive/slow']}"
    for fw in ['next', 'nuxt']
)
ic1 = cell(interaction_rows, framework='next', mode='csr', network='fast', cpu_target=1)
ic6 = cell(interaction_rows, framework='next', mode='csr', network='fast', cpu_target=6)
bc = cell(backend_rows, mode='csr', workload='catalogue')
bi = cell(backend_rows, mode='csr', workload='interactive')
sc = cell(backend_rows, mode='ssr', workload='catalogue')
si = cell(backend_rows, mode='ssr', workload='interactive')

REFS = [
    "[1] S. Kermo and A. Dželihodžić, ‘Comparative Analysis of Server-Side, Client-Side, and Hybrid Rendering Approaches in Modern Web Applications,’ Proc. 25th Int. Symp. INFOTEH-JAHORINA (INFOTEH), 2026, doi: 10.1109/INFOTEH68759.2026.11477683.",
    "[2] S. Pati and Y. Zaki, ‘Evaluating the Efficacy of Next.js: A Comparative Analysis with React.js on Performance, SEO, and Global Network Equity,’ Proc. The Web Conference, 2025, doi: 10.1145/3701716.3715565.",
    "[3] M. Savenko and K. Babii, ‘Performance Optimization Strategies for Large-Scale Web Applications Using Next.js,’ IEEE Access, vol. 13, pp. 217376–217386, 2025, doi: 10.1109/ACCESS.2025.3647563.",
    "[4] K. Kowalczyk and T. Szandala, ‘Enhancing SEO in Single-Page Web Applications in Contrast With Multi-Page Applications,’ IEEE Access, vol. 12, pp. 11597–11614, 2024, doi: 10.1109/ACCESS.2024.3355740.",
    "[5] M. Fahrudin, T. F. Kusumasari, and E. N. Alam, ‘A Performance Comparison of Frontend Rendering Strategies in Laravel Applications,’ Proc. 9th Int. Conf. Electrical, Electronics and Information Engineering (ICEEIE), 2025, doi: 10.1109/ICEEIE66203.2025.11252452.",
    "[6] J. Vepsäläinen, A. Hellas, and P. Vuorimaa, ‘Overview of Web Application Performance Optimization Techniques,’ in Web Information Systems and Technologies (WEBIST 2023), LNBIP, vol. 543, Springer, 2025, pp. 45–62, doi: 10.1007/978-3-031-89621-7_3.",
    "[7] T. F. Iskandar, M. Lubis, T. F. Kusumasari, and A. R. Lubis, ‘Comparison between client-side and server-side rendering in the web development,’ IOP Conf. Ser.: Mater. Sci. Eng., vol. 801, 012136, 2020, doi: 10.1088/1757-899X/801/1/012136.",
    "[8] M. Nottingham, ‘HTTP Cache-Control Extensions for Stale Content,’ IETF RFC 5861, May 2010, doi: 10.17487/RFC5861.",
    "[9] Next.js, ‘Incremental Static Regeneration,’ https://nextjs.org/docs/app/guides/incremental-static-regeneration (accessed Dec. 23, 2026).",
    "[10] Nuxt, ‘Rendering Modes,’ https://nuxt.com/docs/4.x/guide/concepts/rendering (accessed Dec. 23, 2026).",
    "[11] D. Chen, ‘Online Retail,’ UCI Machine Learning Repository, 2015, doi: 10.24432/C5BW33, CC BY 4.0.",
    "[12] GoogleChrome, ‘Lighthouse: Throttling,’ https://github.com/GoogleChrome/lighthouse/blob/main/docs/throttling.md (accessed Dec. 23, 2026).",
    "[13] Grafana Labs, ‘k6 Metrics,’ https://grafana.com/docs/k6/latest/using-k6/metrics/reference/ (accessed Dec. 23, 2026).",
]

# Each block: ('title'|'author'|'affil'|'head'|'para'|'fig'|'ref'|'cols', content)
BLOCKS = [
    ('title', TITLE),
    ('author', AUTHOR),
    ('affil', AFFILIATION),
    ('head', 'Abstract'),
    ('para', (
        f"Web rendering strategies trade initial display speed against data freshness and server work. "
        f"This study compares client-side rendering (CSR), server-side rendering (SSR), static site generation (SSG), "
        f"and revalidating caches in Next.js and Nuxt using a shared versioned API and three matched workloads. "
        f"A frozen main benchmark collected 480 valid local browser visits across two network and two CPU emulation targets "
        f"(five repeats per cell); {invalid_label} {invalid_verb} retained separately. "
        f"On the fast profile, pooled LCP medians (CSR/SSR/SSG/warm ISR or SWR) were {modes('next', 'fast')} ms in Next.js "
        f"and {modes('nuxt', 'fast')} ms in Nuxt. "
        f"On the slow profile, medians were {modes('next', 'slow')} ms and {modes('nuxt', 'slow')} ms, respectively. "
        f"A constrained page selector trained on 360 visits achieved {fmt(hold['median_regret_ms'])} ms median regret across "
        f"120 internally held-out visits, whereas fixed SSR achieved 0 ms median regret. "
        f"Follow-up local experiments examined Lighthouse navigation, concurrent HTTP load, scripted clicks, "
        f"backend API delay, and a historical public product snapshot."
    )),
    ('para', 'Keywords: web rendering; CSR; SSR; SSG; ISR; LCP; held-out validation'),
    ('cols', None),
    ('head', '1. Introduction'),
    ('para', (
        'Modern web applications can assemble HTML in the browser, on each server request, at build time, '
        'or through a revalidating cache. Each option changes where computation runs, how quickly main content appears, '
        'and how soon source updates become visible. Earlier rendering comparisons often vary the framework, backend, '
        'or workload simultaneously [1]–[7].'
    )),
    ('para', (
        'This study compares four rendering modes across two frameworks under controlled network, CPU, backend-delay, '
        'and freshness conditions, and evaluates a transparent page-selection rule on held-out scenarios. '
        'Three research questions guide the work. RQ1 examines how the four modes affect browser Largest Contentful Paint (LCP) '
        'under emulated network and CPU profiles. RQ2 observes how a source data update propagates through SSR, SSG, '
        'and revalidating caches. RQ3 tests whether a selector trained without reserved slow-network scenarios approaches '
        'the best eligible LCP and compares it against fixed baselines and a manual page map. '
        'An earlier 216-visit pilot informed the design of this protocol, while all main observations are newly collected.'
    )),
    ('head', '2. Related Work'),
    ('para', (
        'Kermo and Dželihodžić compared CSR, SSR, and hybrid rendering on an event-booking application backed by a '
        'common server stack [1]. Pati and Zaki evaluated Next.js and React across network and CPU profiles, examining '
        'both performance and SEO [2]. Savenko and Babii studied optimization strategies in Next.js, combining SSR, ISR, '
        'edge middleware, and code splitting with prefetching for large-scale applications [3].'
    )),
    ('para', (
        'Kowalczyk and Szandala compared single-page, multi-page, and isomorphic rendering for SEO and crawlability, '
        'finding that delivering initial HTML from the server narrows the visibility gap [4]. '
        'Fahrudin et al. compared frontend rendering strategies in Laravel applications [5]. '
        'Vepsäläinen et al. reviewed web performance optimization techniques, highlighting hydration overhead and '
        'Core Web Vitals when evaluating framework abstractions [6]. Iskandar et al. compared client and server rendering '
        'on a simpler interface [7].'
    )),
    ('para', (
        'Across these studies, the combination of a within-framework four-route matrix, three matched workloads, '
        'explicit cache-state verification, and a whole-scenario policy holdout remains underexplored in the reviewed set. '
        'Revalidation behavior follows HTTP stale-while-revalidate (SWR) principles in RFC 5861 [8] and the '
        'official Next.js and Nuxt documentation [9], [10].'
    )),
    ('head', '3. System and Experimental Design'),
    ('para', (
        'Application. A deterministic Node API served a versioned 48-product catalogue and article. '
        'Production builds of Next.js and Nuxt implemented content, catalogue, and interactive cart routes in CSR, SSR, '
        'SSG, and a revalidating route (Next.js ISR or Nuxt Node-server SWR). Visible product text, card counts, '
        'CSS source, and interaction flows matched across frameworks, though generated HTML shells and byte sizes differed. '
        'Cart state stayed client-side in every mode. All services ran over loopback on one macOS arm64 host.'
    )),
    ('para', (
        'Mode semantics. CSR constructs content in the browser after loading JavaScript; SSR renders HTML per request; '
        'SSG serves build-time HTML. Next.js ISR prebuilt its initial output, whereas Nuxt local SWR generated output on '
        'the first request. To measure warm-cache navigation consistently, each revalidating route received two direct HTTP '
        'prewarm reads immediately before every fresh browser visit, with response headers logged.'
    )),
    ('para', (
        'Main benchmark plan. A frozen 480-row schedule covered two frameworks × four modes × three workloads × '
        'fast/slow networks × nominal CPU 1×/6× × five repetitions. Framework and mode order were randomized within '
        'workload–network–CPU–repetition blocks at a 390 × 844 viewport. A 256 KiB loopback calibration transfer took '
        'about 258 ms (fast target: 10 Mbps, 40 ms RTT) and 1615 ms (slow target: 1.6 Mbps, 300 ms RTT). '
        'The nominal 6× CPU setting yielded about 3× slowdown on a calibration loop.'
    )),
    ('para', (
        'Instrumentation and analysis. Headless Chrome via Playwright recorded PerformanceObserver LCP (with element tag '
        'and text), CLS, First Contentful Paint (FCP), Navigation Timing TTFB, encoded transfer bytes, API version, '
        'commit hash, and a trace zip per visit. Valid runs required HTTP 200, positive paint and TTFB values, '
        'source version 1, a nonempty trace, and prewarm records for ISR/SWR. Mode summaries pool five repeats per cell '
        '(96 cells). Within-framework effects compare each non-CSR mode against CSR inside 120 matched four-mode blocks '
        'using medians, observed ranges, and 5000-resample stratified bootstrap intervals.'
    )),
    ('para', (
        'Supplementary checks. After completing the main benchmark, five separate local protocols were frozen before '
        'their own runs: 72 Lighthouse mobile-simulation audits [12], 160 scripted pointer clicks (v2), '
        '24 k6 HTTP load cells at 1, 5, and 20 virtual users [13], 96 visits using a 48-product UCI Online Retail snapshot [11], '
        'and 80 Next.js visits routed through a 200 ms API-delay proxy. Each dataset is archived and analyzed separately.'
    )),
    ('head', '4. Rendering Results'),
    ('para', (
        f"Data quality. Every planned index yielded one valid main observation; {invalid_label} (a Nuxt SWR run showing "
        f"stale version 2) {invalid_verb} preserved in the raw archive and replaced with a new run ID. "
        f"All valid visits share one browser version, Git commit, and fixture hash. The earlier 216 pilot visits remain separate."
    )),
    ('para', (
        f"Fast network. Pooling three workloads and two CPU targets (30 visits per framework and mode), Next.js "
        f"CSR/SSR/SSG/warm ISR LCP medians were {modes('next', 'fast')} ms. Nuxt CSR/SSR/SSG/warm SWR medians were "
        f"{modes('nuxt', 'fast')} ms. Median matched SSR–CSR differences were {e('next', 'fast', 'ssr')} ms "
        f"(interval {iv('next', 'fast', 'ssr')}) in Next.js and {e('nuxt', 'fast', 'ssr')} ms "
        f"(interval {iv('nuxt', 'fast', 'ssr')}) in Nuxt. Fig. 1 displays all 24 fast-network mode cells with observed ranges."
    )),
    ('fig', ('main-lcp-fast-column.png', 'Fig. 1. Fast-network LCP cell medians and observed ranges (n = 5 per point). The fourth route was prewarmed.')),
    ('para', (
        f"Slow network. Next.js LCP medians were {modes('next', 'slow')} ms, and Nuxt medians were {modes('nuxt', 'slow')} ms "
        f"(Fig. 2). Median matched SSR–CSR differences were {e('next', 'slow', 'ssr')} ms "
        f"(interval {iv('next', 'slow', 'ssr')}) and {e('nuxt', 'slow', 'ssr')} ms "
        f"(interval {iv('nuxt', 'slow', 'ssr')}), respectively. Framework shell and bundle differences confound direct "
        f"cross-framework comparisons, so primary mode effects are read within each framework."
    )),
    ('fig', ('main-lcp-slow-column.png', 'Fig. 2. Slow-network LCP cell medians and observed ranges (n = 5 per point).')),
    ('head', '5. Freshness and Page Selection'),
    ('para', (
        'Freshness sequence. In a controlled update probe, the API changed from version 1 to 2. '
        'Both SSR routes served version 2 immediately, whereas SSG stayed at version 1. '
        'After the five-second revalidation interval, Next.js ISR and Nuxt SWR served stale version 1 once '
        'and then refreshed to version 2 on subsequent requests. A separate scripted-click supplement superseded '
        'an earlier 24-trial polling cart probe.'
    )),
    ('para', (
        'Policy design. The selector trained on 360 visits, holding out all 120 slow-network, nominal CPU 6× visits '
        'across six framework–workload groups. Catalogue SSG was marked ineligible to reflect a five-second freshness '
        'requirement. A 20 ms near-tie band and deterministic tie preferences were frozen prior to main collection. '
        'For each framework–workload–network combination, the rule picked the eligible mode with the lowest training median LCP.'
    )),
    ('para', (
        f"Holdout results. Selected slow-network modes were {sel}. Across the six held-out groups, median regret "
        f"against the measured best eligible mode was {fmt(hold['median_regret_ms'])} ms, and "
        f"{hold['within_20ms_of_best_count']}/6 groups stayed within 20 ms of that best. "
        f"Fixed SSR achieved 0 ms median regret, compared with {fmt(hold['fixed_baselines']['isr']['median_regret_ms'])} ms "
        f"for fixed ISR/SWR and {fmt(hold['fixed_baselines']['csr']['median_regret_ms'])} ms for fixed CSR. "
        f"The selector therefore did not outperform fixed SSR on this metric. Against the frozen manual map "
        f"(SSG content, ISR/SWR catalogue, CSR interactive), manual-minus-selected LCP had median "
        f"{fmt(hold['median_gain_vs_manual_ms'])} ms (interval "
        f"[{fmt(hold['manual_gain_descriptive_bootstrap_2_5_ms'])}, {fmt(hold['manual_gain_descriptive_bootstrap_97_5_ms'])}] ms). "
        f"Both agreed on four groups; choosing SSG over CSR for interactive pages reduced LCP by 1136 ms in Next.js "
        f"and 1348 ms in Nuxt."
    )),
    ('head', '6. Supplementary Results'),
    ('para', (
        f"Lighthouse navigation. Using Lighthouse 13.9.1 mobile simulation [12], all 72 audits completed with zero TBT and CLS. "
        f"Content-page LCP medians were {rounded(lh_rows, 'lcp_ms_median', framework='next', mode='csr', workload='content')}/"
        f"{rounded(lh_rows, 'lcp_ms_median', framework='next', mode='ssr', workload='content')} ms for Next.js CSR/SSR "
        f"and {rounded(lh_rows, 'lcp_ms_median', framework='nuxt', mode='csr', workload='content')}/"
        f"{rounded(lh_rows, 'lcp_ms_median', framework='nuxt', mode='ssr', workload='content')} ms for Nuxt CSR/SSR."
    )),
    ('para', (
        f"Historical product data. Replacing synthetic product names and prices with a 48-product UCI Online Retail "
        f"snapshot [11] across 96 visits produced a {real_abs_delta()} ms median absolute LCP difference from matched "
        f"synthetic cells (32 pairs). CSR stayed slower than the best non-CSR mode in all eight scenario groups, "
        f"while small near ties among SSR, SSG, and warm caches occasionally reordered."
    )),
    ('para', (
        f"Concurrent HTTP load. The 24 k6 cells [13] executed 29,995 measured-window requests with zero HTTP failures. "
        f"At 20 virtual users, p95 document response duration was "
        f"{float(cell(load_rows, framework='next', mode='ssr', vus=20)['http_duration_p95_ms']):.1f}/"
        f"{float(cell(load_rows, framework='next', mode='ssg', vus=20)['http_duration_p95_ms']):.1f} ms "
        f"for Next.js SSR/SSG and "
        f"{float(cell(load_rows, framework='nuxt', mode='ssr', vus=20)['http_duration_p95_ms']):.1f}/"
        f"{float(cell(load_rows, framework='nuxt', mode='ssg', vus=20)['http_duration_p95_ms']):.1f} ms "
        f"for Nuxt SSR/SSG. Per-cell throughput and CPU/RSS samples are available in the repository archive."
    )),
    ('para', (
        f"Scripted click interaction. The corrected 160-trial click study measured time from pointerdown to cart DOM mutation "
        f"and to a second animation-frame callback (a custom post-paint opportunity proxy). In Next.js CSR on the fast profile, "
        f"the DOM-update median rose from {ic1['dom_update_median_ms']} ms (CPU 1×) to {ic6['dom_update_median_ms']} ms (CPU 6×), "
        f"while the double-frame proxy fell from {ic1['paint_proxy_median_ms']} to {ic6['paint_proxy_median_ms']} ms. "
        f"Twenty-one earlier DOM-only v1 attempts were excluded and archived."
    )),
    ('para', (
        f"Backend API delay. In 80 Next.js visits using a 200 ms API proxy, CSR LCP medians rose "
        f"{bc['added_lcp_ms']} ms (catalogue) and {bi['added_lcp_ms']} ms (interactive), with unchanged document TTFB. "
        f"SSR LCP rose {sc['added_lcp_ms']} ms and {si['added_lcp_ms']} ms, accompanied by about 169 ms higher document TTFB. "
        f"SSG and warm ISR LCP shifted by only 0–12 ms."
    )),
    ('head', '7. Threats to Validity'),
    ('para', (
        'All measurements ran on one macOS arm64 host over loopback with three simple workloads, one mobile viewport, '
        'and one browser build; no CDN, real network path, or mobile hardware was used. '
        'The nominal 6× CPU setting delivered roughly 3× slowdown on a calibration loop, so emulation results '
        'do not map directly to physical devices. Prewarming does not eliminate the cold-state difference between '
        'prebuilt Next.js ISR and first-request Nuxt Node SWR, and one freshness cycle cannot characterize staleness distributions.'
    )),
    ('para', (
        'The whole-scenario holdout shares the same application and host as training, making it an internal rather than '
        'external validation. The 20 ms near-tie threshold is a design rule rather than statistical equivalence, '
        'and the selector optimizes LCP without a server-cost weight. All five supplementary datasets were planned '
        'after main outcomes were observed. Lighthouse simulates throttling under a different model than CDP and is '
        'not pooled with the main matrix. The k6 test covers one 30-second run per cell with generator and server sharing '
        'a host; it measures HTTP responses rather than browser rendering or saturation capacity, and sampled CPU/RSS '
        'values do not yield isolated per-request server cost. The UCI product snapshot is a historical convenience sample '
        'with synthetic category labels, not external deployment validation. Finally, the double-frame click proxy '
        'exhibits frame-scheduling reversal under CPU throttling and is not field Interaction to Next Paint (INP), '
        'and SEO ranking, accessibility, and real-user traffic were not evaluated.'
    )),
    ('head', '8. Conclusion'),
    ('para', (
        'This study presents reproducible local measurements for CSR, SSR, SSG, and revalidating caches across Next.js '
        'and Nuxt, together with a constrained page selector evaluated on internally held-out scenarios. '
        'SSR, SSG, and prewarmed caches substantially outperformed CSR on LCP within each framework, especially on the '
        'slow profile. The selector stayed within 20 ms of the best eligible mode across all six held-out groups, '
        'but fixed SSR achieved lower median regret (0 vs. 6 ms). Supplementary checks clarify how Lighthouse simulation, '
        'HTTP load, scripted DOM updates, backend delay, and real product text behave in this setup. '
        'Evaluating multiple hosts, live networks, richer applications, repeated load trials, and field interaction '
        'metrics remains necessary for generalizable recommendations.'
    )),
    ('head', 'Data Availability'),
    ('para', (
        'Source code, benchmark plans, raw data archives, analysis scripts, and replay tools are publicly available at:'
    )),
    ('url', 'https://github.com/MrNihalT/ResearchPepper'),
    ('head', 'References'),
] + [('ref', r) for r in REFS]


def build_with_python_docx(out: Path) -> None:
    from docx import Document
    from docx.enum.section import WD_SECTION_START
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1.25)
    s = doc.styles['Normal']
    s.font.name = 'Times New Roman'
    s.font.size = Pt(11)
    s.paragraph_format.line_spacing = 1
    s.paragraph_format.space_after = Pt(4)

    for kind, content in BLOCKS:
        if kind == 'title':
            p = doc.add_paragraph(style='Normal')
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(5)
            r = p.add_run(content); r.font.size = Pt(14); r.bold = True
        elif kind == 'author':
            p = doc.add_paragraph(style='Normal')
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(content); r.font.size = Pt(12)
        elif kind == 'affil':
            p = doc.add_paragraph(style='Normal')
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(7)
            r = p.add_run(content); r.font.size = Pt(10)
        elif kind == 'head':
            p = doc.add_paragraph(style='Normal')
            p.paragraph_format.space_before = Pt(7)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            p.add_run(content).bold = True
        elif kind == 'para':
            doc.add_paragraph(style='Normal').add_run(content)
        elif kind == 'url':
            p = doc.add_paragraph(style='Normal')
            p.paragraph_format.space_after = Pt(4)
            p.add_run(content).font.size = Pt(9.5)
        elif kind == 'cols':
            body = doc.add_section(WD_SECTION_START.CONTINUOUS)
            body.top_margin = body.bottom_margin = body.left_margin = body.right_margin = Inches(1.25)
            cols = body._sectPr.xpath('./w:cols')[0]
            cols.set(qn('w:num'), '2')
            cols.set(qn('w:space'), '360')
        elif kind == 'fig':
            name, caption = content
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(str(ROOT / 'figures' / name), width=Inches(2.58))
            c = doc.add_paragraph(style='Normal')
            c.paragraph_format.space_after = Pt(5)
            c.add_run(caption).font.size = Pt(9)
        elif kind == 'ref':
            p = doc.add_paragraph(style='Normal')
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_together = True
            p.add_run(content).font.size = Pt(10)

    doc.core_properties.title = TITLE
    doc.core_properties.author = AUTHOR
    doc.core_properties.subject = 'Controlled local web rendering study and internal holdout'
    doc.save(out)


def build_with_stdlib_template(out: Path) -> None:
    import xml.etree.ElementTree as ET

    template = out
    assert template.exists(), f"Template DOCX not found: {template}"
    ns_w = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    ns_r = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    ns_a = 'http://schemas.openxmlformats.org/drawingml/2006/main'

    with zipfile.ZipFile(template, 'r') as zin:
        orig_xml = zin.read('word/document.xml').decode('utf-8')
        entries = {item.filename: zin.read(item.filename) for item in zin.infolist()}
        infos = zin.infolist()

    # Extract existing drawing runs (rId9, rId10) and sectPr blocks verbatim.
    root = ET.fromstring(orig_xml)
    drawings = {}
    for p in root.findall(f'.//{{{ns_w}}}p'):
        for blip in p.findall(f'.//{{{ns_a}}}blip'):
            rid = blip.attrib.get(f'{{{ns_r}}}embed')
            draw = p.find(f'.//{{{ns_w}}}drawing')
            if rid and draw is not None:
                drawings[rid] = ET.tostring(draw, encoding='unicode')

    # Rebuild using clean raw substring slices for document header/sectPr to preserve namespaces.
    body_open = orig_xml.index('<w:body>') + len('<w:body>')
    doc_prefix = orig_xml[:body_open]
    # Grab the first sectPr (inside pPr) and final body sectPr
    sect_blocks = []
    start = 0
    while True:
        idx = orig_xml.find('<w:sectPr', start)
        if idx == -1:
            break
        end = orig_xml.index('</w:sectPr>', idx) + len('</w:sectPr>')
        sect_blocks.append(orig_xml[idx:end])
        start = end
    assert len(sect_blocks) == 2 and 'rId9' in drawings and 'rId10' in drawings

    # Extract drawing XML directly from raw string to keep namespace prefixes untouched.
    raw_drawings = {}
    for rid in ('rId9', 'rId10'):
        pos = orig_xml.index(f'r:embed="{rid}"')
        d_start = orig_xml.rindex('<w:drawing>', 0, pos)
        d_end = orig_xml.index('</w:drawing>', pos) + len('</w:drawing>')
        raw_drawings[rid] = orig_xml[d_start:d_end]

    fig_map = {'main-lcp-fast-column.png': 'rId9', 'main-lcp-slow-column.png': 'rId10'}
    parts = []
    for kind, content in BLOCKS:
        if kind == 'title':
            parts.append(
                f'<w:p><w:pPr><w:spacing w:after="100"/><w:jc w:val="center"/></w:pPr>'
                f'<w:r><w:rPr><w:b/><w:sz w:val="28"/></w:rPr><w:t>{escape(content)}</w:t></w:r></w:p>'
            )
        elif kind == 'author':
            parts.append(
                f'<w:p><w:pPr><w:spacing w:after="40"/><w:jc w:val="center"/></w:pPr>'
                f'<w:r><w:rPr><w:sz w:val="24"/></w:rPr><w:t>{escape(content)}</w:t></w:r></w:p>'
            )
        elif kind == 'affil':
            parts.append(
                f'<w:p><w:pPr><w:spacing w:after="140"/><w:jc w:val="center"/></w:pPr>'
                f'<w:r><w:rPr><w:sz w:val="20"/></w:rPr><w:t>{escape(content)}</w:t></w:r></w:p>'
            )
        elif kind == 'head':
            parts.append(
                f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="140" w:after="40"/></w:pPr>'
                f'<w:r><w:rPr><w:b/></w:rPr><w:t>{escape(content)}</w:t></w:r></w:p>'
            )
        elif kind == 'para':
            parts.append(f'<w:p><w:r><w:t xml:space="preserve">{escape(content)}</w:t></w:r></w:p>')
        elif kind == 'url':
            parts.append(
                f'<w:p><w:pPr><w:spacing w:after="80"/></w:pPr>'
                f'<w:r><w:rPr><w:sz w:val="19"/></w:rPr><w:t>{escape(content)}</w:t></w:r></w:p>'
            )
        elif kind == 'cols':
            parts.append(f'<w:p><w:pPr>{sect_blocks[0]}</w:pPr></w:p>')
        elif kind == 'fig':
            name, caption = content
            rid = fig_map[name]
            parts.append(
                f'<w:p><w:pPr><w:keepNext/><w:spacing w:after="20"/><w:jc w:val="center"/></w:pPr>'
                f'<w:r>{raw_drawings[rid]}</w:r></w:p>'
            )
            parts.append(
                f'<w:p><w:pPr><w:spacing w:after="100"/></w:pPr>'
                f'<w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:t>{escape(caption)}</w:t></w:r></w:p>'
            )
        elif kind == 'ref':
            parts.append(
                f'<w:p><w:pPr><w:keepLines/><w:spacing w:after="40"/></w:pPr>'
                f'<w:r><w:rPr><w:sz w:val="20"/></w:rPr><w:t>{escape(content)}</w:t></w:r></w:p>'
            )

    new_xml = (doc_prefix + ''.join(parts) + sect_blocks[1] + '</w:body></w:document>').encode('utf-8')
    entries['word/document.xml'] = new_xml
    entries['word/media/image1.png'] = (ROOT / 'figures/main-lcp-fast-column.png').read_bytes()
    entries['word/media/image2.png'] = (ROOT / 'figures/main-lcp-slow-column.png').read_bytes()

    tmp_out = out.with_suffix('.docx.tmp')
    with zipfile.ZipFile(tmp_out, 'w', compression=zipfile.ZIP_DEFLATED) as zout:
        for info in infos:
            zout.writestr(info, entries[info.filename])
    shutil.move(tmp_out, out)


def main() -> None:
    out = ROOT / 'paper/main.docx'
    try:
        import docx  # noqa: F401
        build_with_python_docx(out)
        mode = 'python-docx'
    except ModuleNotFoundError:
        build_with_stdlib_template(out)
        mode = 'stdlib-ooxml'
    print(f'{out} (built via {mode})')


if __name__ == '__main__':
    main()
