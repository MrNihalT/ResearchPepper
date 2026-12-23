#!/usr/bin/env python3
"""Unvalidated design-time page rule; this is a proposal, not a fitted model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PageNeeds:
    public_indexable_content: bool
    changes_within_seconds: bool
    tolerates_stale_for_five_seconds: bool
    browser_only_private_data: bool


def recommend(needs: PageNeeds) -> tuple[str, str]:
    if needs.browser_only_private_data and not needs.public_indexable_content:
        return "csr", "Private browser-only data; server HTML is not required."
    if needs.changes_within_seconds:
        if needs.tolerates_stale_for_five_seconds:
            return "isr_or_swr", "Five-second stale-while-revalidate tolerance; check deployment semantics."
        return "ssr", "Fresh source content required on each request."
    return "ssg", "Content can be fixed at build time."


if __name__ == "__main__":
    examples = [
        PageNeeds(True, False, False, False),
        PageNeeds(True, True, False, False),
        PageNeeds(True, True, True, False),
        PageNeeds(False, True, False, True),
    ]
    for example in examples:
        print(example, recommend(example))
