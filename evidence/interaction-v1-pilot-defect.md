# Interaction instrument pilot correction

At 2026-12-23 23:18 Asia/Kolkata, the first interaction runner from commit `e3f6274` was stopped after 21 raw attempts: 20 produced a pointerdown-to-DOM-mutation time and one failed when the browser was interrupted. The runner did not wait for a paint opportunity, so these values are **not** used as click-to-visible-update timings in the paper. They remain in `reproducibility/interaction-v1-pilot-raw.tar.gz`, SHA-256 `708964758c4417a0577bbd9e9265d53895a5f5e44d43a70425f564442381e2f3`.

Version 2 records both the DOM mutation and a second animation-frame callback after the mutation. Its primary metric is a post-paint **opportunity proxy** in milliseconds, not actual pixel-presentation time and not INP. The v2 protocol, config and code use a new raw directory and were committed before v2 collection. The initial v1 attempts cannot be pooled with v2.
