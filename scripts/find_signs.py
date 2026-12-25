#!/usr/bin/env python3
"""Find countable signs of AI-style writing in an English text, line by line.

A hit is a line to look at, never proof that a machine wrote it. Words the writer uses in their own samples are
left alone. Needs only the Python standard library.

usage: python3 find_signs.py TEXT [--samples OWN1 OWN2] [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

# Stock words, stems with their usual endings. This list and SIGNS are based on the same Wikipedia page as
# references/signs.md and share its licence, CC BY-SA 4.0. The rest of this file is MIT.
STOCK = [
    r"align(?:s|ed|ing)? with", r"boast(?:s|ed|ing)?", r"bolster(?:s|ed|ing)?", r"crucial(?:ly)?", r"delv(?:e|es|ed|ing)",
    r"emphasi[sz]ing", r"enduring", r"enhanc(?:e|es|ed|ing|ement)", r"foster(?:s|ed|ing)?", r"garner(?:s|ed|ing)?", r"interplay",
    r"intricate(?:ly)?", r"intricacies", r"meticulous(?:ly)?", r"pivotal", r"robust", r"seamless(?:ly)?", r"showcas(?:e|es|ed|ing)", r"tapestry",
    r"testament", r"underscor(?:e|es|ed|ing)", r"vibrant", r"groundbreaking", r"renowned", r"nestled", r"evolving landscape", r"game[- ]changer",
    r"elevat(?:e|es|ing) your", r"unlock(?:s|ing)? (?:the|your|new)", r"valuable insights?", r"in the heart of", r"commitment to",
]
SIGNS: List[Tuple[str, str]] = [
    ("stock word", r"\b(?:" + "|".join(STOCK) + r")\b"),
    ("puffed-up 'is'", r"\b(?:serves?|served|serving|stands?|stood|functions?|operates?|acts?) as (?:a|an|the|our|your|one)\b|\bmarks a\b|\brepresents a (?:shift|step|milestone|commitment)\b"),
    ("not this, but that", r"\bnot (?:just|only|merely|simply)\b[^.!?\n]{1,90}?(?:,|;|\bbut\b|\s-|\u2013|\u2014)"
                           r"|\b(?:isn['\u2019]t|aren['\u2019]t|wasn['\u2019]t|is not|are not|not) (?:about )?[^.!?,;\n]{1,60}[,;.] ?(?:it|this|that|they|we)(?:['\u2019]s|['\u2019]re| is| are)\b"
                           r"|\bnot [^.!?,;\n]{1,40}, but\b|\brather than (?:just|merely|simply)\b"),
    ("everything in threes", r"\b[\w'\u2019-]+(?: [\w'\u2019-]+){0,2}, [\w'\u2019-]+(?: [\w'\u2019-]+){0,2},? (?:and|or) [\w'\u2019-]+"),
    ("-ing tail", r", (?:highlighting|underscoring|emphasi[sz]ing|ensuring|reflecting|symboli[sz]ing|contributing to|fostering|enhancing|showcasing|making it|allowing|enabling|helping)\b"),
    ("nameless experts", r"\b(?:experts (?:say|agree|argue|believe)|studies (?:show|suggest)|research (?:shows|suggests)|industry reports|observers|many (?:people )?(?:say|believe))\b"),
    ("false lead-in", r"\b(?:it(?:['\u2019]s| is) (?:important|worth|crucial|essential) (?:to (?:note|remember|mention)|noting|mentioning)|in today['\u2019]s [\w -]{1,30}|at the end of the day|when it comes to|let['\u2019]s dive)\b"),
    ("summing-up line", r"(?:^|(?<=[.!?] ))(?:in summary|in conclusion|overall|ultimately),"),
    ("challenges, then a happy end", r"\bdespite (?:these|the|its|their) (?:\w+ )?challenges\b"),
    ("chatbot leftovers", r"\b(?:i hope this (?:helps|email finds you well|message finds you well)|here(?:['\u2019]s| is) (?:a|the|your) (?:revised|polished|refined|draft|more)|as an ai\b|would you like me to)|(?:^|(?<=[.!?] ))(?:certainly|absolutely|of course)!"),
    ("blank left open", r"\[(?:your|insert|add|company|client|name|date)[^\]\n]{0,40}\]|\bINSERT_\w+|\b20\d\d-XX-XX\b"),
    ("markup left in", r"\*\*[^*\n]+\*\*|^#{1,6} \S|^\s*[-*] \*\*|contentReference\[|\butm_source="),
    ("emoji bullet", r"^\s*(?:[-*] )?[\u2600-\u27BF\U0001F300-\U0001FAFF]\ufe0f? ?\S"),
]


def words(text: str) -> List[str]:
    """Plain lowercase words."""
    return re.findall(r"[^\W\d_]+(?:['\u2019-][^\W\d_]+)*", text.lower())


def own_words(samples: List[str]) -> Set[str]:
    """Words in the writer's own samples."""
    return {w for s in samples for w in words(s)}


def find(text: str, own: Set[str], own_dashes: bool = False) -> List[Dict[str, Any]]:
    """Every hit with its line number, exact words and sign."""
    hits: List[Dict[str, Any]] = []
    for n, line in enumerate(text.splitlines(), 1):
        for sign, pattern in SIGNS:
            for m in re.finditer(pattern, line, re.I | re.M):
                found = m.group().strip(" ,;")
                if sign == "stock word" and set(words(found)) <= own:
                    continue
                # amounts and names are real lists, not a figure of speech
                if sign == "everything in threes" and (re.search(r"\d", found) or re.search(r", [A-Z][\w' -]*,? (?:and|or) [A-Z]", found)):
                    continue
                hits.append({"line": n, "sign": sign, "words": found})
        dashes = line.count("\u2014") + len(re.findall(r" \u2013 ", line))
        if dashes and not own_dashes:
            hits.append({"line": n, "sign": "long dash", "words": f"{dashes} in this line"})
    return hits


def habits(text: str) -> Dict[str, Any]:
    """Countable habits of a text, to compare a rewrite with the writer's own samples."""
    sentences = [s for s in re.split(r"(?<=[.!?])\s+|\n+", text) if words(s)]
    lengths = [len(words(s)) for s in sentences] or [0]
    total = max(1, len(words(text)))
    return {
        "words": total,
        "sentences": len(sentences),
        "words per sentence": round(statistics.mean(lengths), 1),
        "longest sentence": max(lengths),
        "contractions per 100 words": round(100 * len(re.findall(r"\b\w+['\u2019](?:s|t|re|ve|ll|d|m)\b", text, re.I)) / total, 1),
        "exclamation marks": text.count("!"),
        "questions": text.count("?"),
        "long dashes": text.count("\u2014"),
    }


def read(path: str) -> str:
    """A text file, or standard input for a single dash."""
    return sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8-sig")


def main() -> int:
    """Print the hits and the habits."""
    ap = argparse.ArgumentParser(description="Find countable signs of AI-style writing in an English text.")
    ap.add_argument("text", help="text file, or - for standard input")
    ap.add_argument("--samples", nargs="*", default=[], help="files the writer wrote themselves")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        text, samples = read(a.text), [read(s) for s in a.samples]
    except (OSError, UnicodeDecodeError) as e:
        print(f"Could not read the text: {e}")
        return 2
    if not words(text):
        print("The text is empty.")
        return 2
    hits = find(text, own_words(samples), any("\u2014" in s or " \u2013 " in s for s in samples))
    if a.json:
        print(json.dumps({"hits": hits, "text": habits(text), "samples": habits("\n".join(samples)) if samples else None}, indent=1, ensure_ascii=False))
        return 0
    print(f"{len(hits)} places to look at in {habits(text)['words']} words. A hit is a reason to look, not proof of anything.")
    for h in hits:
        print(f"  line {h['line']}: {h['sign']}: {h['words']}")
    print("\nHABITS" + (" (this text | their own samples)" if samples else ""))
    mine = habits("\n".join(samples)) if samples else {}
    for k, v in habits(text).items():
        print(f"  {k}: {v}" + (f" | {mine[k]}" if samples else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
