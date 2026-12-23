#!/usr/bin/env python3
"""Build the editable ICETCSIT pilot manuscript from frozen derived results."""

from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "paper" / "pilot.docx"
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1.25)

style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(11)
style.paragraph_format.line_spacing = 1
style.paragraph_format.space_after = Pt(4)

def para(text="", bold_prefix=None, align=None):
    p = doc.add_paragraph(style="Normal")
    if bold_prefix:
        p.add_run(bold_prefix).bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    if align is not None:
        p.alignment = align
    return p

def heading(text):
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run(text).bold = True
    return p

def figure(name, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(ROOT / "figures" / name), width=Inches(2.58))
    c = para(caption)
    c.paragraph_format.space_after = Pt(5)
    for run in c.runs:
        run.font.size = Pt(9)

p = para("A Two-Framework Pilot Study of Client, Server, and Static Rendering Under Network and CPU Emulation", align=WD_ALIGN_PARAGRAPH.CENTER)
p.paragraph_format.space_after = Pt(5)
for run in p.runs:
    run.font.size = Pt(14)
    run.bold = True
p = para("Nihal T", align=WD_ALIGN_PARAGRAPH.CENTER)
p.paragraph_format.space_after = Pt(8)
for run in p.runs:
    run.font.size = Pt(12)

heading("Abstract")
para("Rendering choices affect when useful content appears, how quickly source changes reach visitors, and where computation occurs. This pilot compares client-side rendering (CSR), server-side rendering (SSR), and static site generation (SSG) within production builds of Next.js and Nuxt. A deterministic 48-product application supplied content, catalogue, and interactive workloads. A frozen randomized plan contained 216 browser visits: two frameworks, three modes, three workloads, two emulated network profiles, two CPU targets, and three repetitions per cell. All visits passed the predefined validity audit. Across the 72 matched blocks, SSR and SSG had lower measured Largest Contentful Paint (LCP) than CSR in every block. Pooled fast-profile LCP medians were 352/126/130 ms for Next.js CSR/SSR/SSG and 370/124/126 ms for Nuxt; slow-profile medians were 1764/664/668 ms and 2010/668/666 ms, respectively. Separate version-change probes showed immediate SSR visibility, unchanged SSG, and a stale response followed by regeneration in both five-second cache routes. The study is exploratory: one local host, synthetic pages, three repetitions per cell, and no held-out policy validation prevent general performance or optimal-mode claims.")
para("Keywords: web rendering; CSR; SSR; SSG; LCP; performance pilot")

body = doc.add_section(WD_SECTION_START.CONTINUOUS)
body.top_margin = body.bottom_margin = body.left_margin = body.right_margin = Inches(1.25)
cols = body._sectPr.xpath("./w:cols")[0]
cols.set(qn("w:num"), "2")
cols.set(qn("w:space"), "360")

heading("1. Introduction")
para("Modern frameworks offer several ways to deliver the same page. CSR sends a shell and builds useful content in the browser. SSR returns server-rendered HTML for each request. SSG serves HTML generated at build time. Incremental or stale-while-revalidate routes can refresh cached HTML after an interval, but their first-request and expiry semantics depend on the framework and deployment. The supplied conference abstract proposed a broader cross-framework comparison and selection model. With a short submission interval, this paper reports a bounded pilot and keeps untested claims separate from measured observations.")
para("The research questions are: (RQ1) how do the three comparable modes change browser LCP under the chosen network and CPU profiles; and (RQ2) what freshness behavior is visible after the underlying data changes? A later study must test whether any page-level selection rule improves outcomes on held-out scenarios. Here the purpose is to establish an auditable benchmark path, estimate local effects, and expose the limitations of the design.")

heading("2. Related Work")
para("Kermo and Dželihodžić compared CSR, SSR, and a hybrid application with a common backend, emphasizing controlled implementation [1]. Pati and Zaki studied Next.js and React across network and CPU conditions, including SEO considerations [2]. Iskandar et al. compared client and server rendering in a simpler web task [3]. Their interventions and application stacks differ from this within-framework, three-mode pilot. This targeted search does not establish a comprehensive literature gap or priority claim. Official framework documentation guided the mode and cache implementation [4], [5].")

heading("3. Materials and Methods")
para("Application and parity. A Node API served a fixed, versioned catalogue of 48 synthetic products. Both frontends used the same text, data, CSS source, routes, and interactive cart behavior for three workloads: an information page, a 48-card catalogue, and a cart page. Production builds supplied /csr, /ssr, and /ssg routes in each framework. Initial HTML, cache transitions, and 12 browser interaction paths per framework were checked. A visible-content audit found matching text and card counts across the 12 framework–mode–workload pairs. Different document bytes and runtime implementations remain possible confounders.")
para("Experiment. Before viewing pilot outcomes, the plan randomized 216 navigation visits across 24 framework × workload × network × CPU scenarios. Each scenario contained three CSR/SSR/SSG matched blocks, giving 72 blocks and three repetitions per mode cell. The browser viewport was 390 × 844. The fast and slow network targets were calibrated with a 256 KiB resource at about 258 and 1615 ms, respectively. Chrome CPU settings were nominal 1× and 6×; a calibration loop slowed only about 3× in practice. The backend and both frontends ran in production mode on one macOS arm64 machine over loopback. No CDN or geographical network path was involved.")
para("Measurement. A Chrome/Playwright harness recorded PerformanceObserver LCP, FCP, CLS, navigation TTFB, encoded transfer bytes, status, browser version, Git commit, config hash, data version, and a trace per visit. The validity audit required a 200 document response, positive paint/TTFB values, a nonempty trace, and matching frozen-plan metadata. Scripts derive 72 cell summaries (n = 3) and 72 matched-block differences. A stratified 5000-resample bootstrap over the six paired observations per framework × workload × network comparison is descriptive; the few fixed scenarios and runs do not support population inference. No multiple-comparison significance tests were used.")
para("Freshness was tested separately by changing the API version once and reading response HTML before and after the five-second revalidation interval. Next.js ISR was prebuilt; Nuxt used local Node-server stale-while-revalidate (SWR), which rendered on its first request. Those initial cache states are non-equivalent and were excluded from the balanced navigation comparison. A separate 24-trial click probe retried every 25 ms until a cart update appeared; it is a readiness proxy, not Interaction to Next Paint (INP).")

heading("4. Pilot Results")
para("Data quality. All 216 planned visits were present, unique, and valid, with no failed planned runs. The sum of trial durations was 498.74 s (median 2.22 s). The raw archive retains a pre-plan smoke observation and focused probe outside the 216-row analysis. Each balanced cell had three visits. The measured fixture version stayed at 1, and one Git commit and one Chrome version were present across the pilot.")
para("Navigation. Figure 1 shows the fast-profile cell medians and observed ranges. Pooling the 18 observations per framework and mode across workloads and CPU targets, the Next.js fast-profile LCP medians were 352 ms (CSR), 126 ms (SSR), and 130 ms (SSG); the corresponding Nuxt medians were 370, 124, and 126 ms. The matched-block median SSR–CSR differences were −222 ms for Next.js and −240 ms for Nuxt. SSG–CSR differences were −212 and −244 ms. The figure displays six cells per framework and mode, each based on only three trials.")
figure("lcp-fast-column.png", "Fig. 1. Fast-profile LCP cell medians and observed ranges; n = 3 per point. CPU 1×/6× targets are shown separately.")
para("Under the slow profile (Fig. 2), pooled LCP medians were 1764/664/668 ms for Next.js CSR/SSR/SSG and 2010/668/666 ms for Nuxt. Within matched blocks, median SSR–CSR differences were −1106 and −1340 ms; SSG–CSR differences were −1096 and −1344 ms. All 72 SSR–CSR and all 72 SSG–CSR block differences were negative. These are local observations, not evidence that either framework is universally faster. The CSR shells and framework transfer sizes differ, so cross-framework mode rankings cannot be read as pure rendering-mode effects.")
figure("lcp-slow-column.png", "Fig. 2. Slow-profile LCP cell medians and observed ranges; n = 3 per point.")
para("Freshness and interaction. After the data version changed from 1 to 2, both SSR content routes returned version 2 while SSG stayed at version 1. After expiry, each five-second cache route first returned stale version 1 and then version 2 on a later request. This describes one controlled version-change sequence, not a distribution of staleness delays. The 24 click-probe trials all reached a visible cart update; the median content-visible-to-update gap was 26.55 ms, dominated by the 25 ms retry interval. It should not be interpreted as INP or a user-perceived latency estimate.")

heading("5. Discussion and Limits")
para("Within this application, server-delivered content was painted earlier than client-built content in both network profiles, and the gap grew under the slow profile. This pattern is consistent with additional client-side transfer and execution before the measured LCP element appears. The benchmark does not isolate every causal mechanism: framework shells differ, CSS/JavaScript bundles differ, and a single host can contend for CPU and network emulation resources. The LCP element was inspected on sample catalogue routes but not recorded for every trial. Thus an equal LCP definition across all routes cannot be guaranteed.")
para("The workload uses synthetic data, three page types, a mobile viewport, one browser build, one OS/host, and only three repetitions per cell. The network targets represent browser emulation rather than real mobile access; the nominal 6× CPU target yielded about a 3× calibration-loop slowdown. Server CPU and memory, concurrent load, field Web Vitals, SEO ranking, accessibility, and backend-delay interactions were not measured in the balanced pilot. Zero CLS in these visits does not establish visual stability in production. Exploratory bootstrap intervals in the supplement reflect these fixed scenarios and are not confirmatory confidence statements. The fixed manual page policy has no held-out evaluation, so no optimal hybrid or selection-model benefit is claimed.")

heading("6. Conclusion")
para("This reproducible pilot found earlier LCP for SSR and SSG than CSR in all 72 matched local blocks and demonstrated distinct data-freshness behavior in a version-change probe. The result motivates a larger, independently validated comparison. Future work should repeat on separate hosts and real network paths, log the LCP element, include concurrent server cost and interaction metrics, and evaluate a frozen page-selection policy on held-out scenario groups. The present evidence supports only the stated exploratory results.")

heading("References")
refs = [
    "[1] S. Kermo and A. Dželihodžić, ‘Comparative Analysis of Server-Side, Client-Side, and Hybrid Rendering Approaches in Modern Web Applications,’ INFOTEH, 2026, doi: 10.1109/INFOTEH68759.2026.11477683.",
    "[2] S. Pati and Y. Zaki, ‘Evaluating the Efficacy of Next.js: A Comparative Analysis with React.js on Performance, SEO, and Global Network Equity,’ The Web Conference, 2025, doi: 10.1145/3701716.3715565.",
    "[3] T. F. Iskandar, M. Lubis, T. F. Kusumasari, and A. R. Lubis, ‘Comparison between client-side and server-side rendering in the web development,’ IOP Conf. Ser.: Mater. Sci. Eng., vol. 801, 012136, 2020, doi: 10.1088/1757-899X/801/1/012136.",
    "[4] Next.js, ‘Incremental Static Regeneration,’ https://nextjs.org/docs/app/guides/incremental-static-regeneration (accessed Dec. 23, 2026).",
    "[5] Nuxt, ‘Rendering Modes,’ https://nuxt.com/docs/4.x/guide/concepts/rendering (accessed Dec. 23, 2026).",
]
for ref in refs:
    p = para(ref)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_together = True

doc.core_properties.title = "A Two-Framework Pilot Study of Client, Server, and Static Rendering Under Network and CPU Emulation"
doc.core_properties.author = "Nihal T"
doc.core_properties.subject = "Exploratory web rendering performance pilot"
OUT.parent.mkdir(exist_ok=True)
doc.save(OUT)
print(OUT)
