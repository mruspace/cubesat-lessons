#!/usr/bin/env python3
"""Checks the telemetry table and the answer key against the flight log.

  python3 tools/check.py [--flight ../flight]"""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path

from build import LESSON, ROOT, RUN

ap = argparse.ArgumentParser()
ap.add_argument("--flight", default=str(ROOT.parent / "flight"))
flight = Path(ap.parse_args().flight)
rows = list(csv.DictReader(open(LESSON / "telemetry.csv")))
summary = (flight / RUN / "summary-reset.txt").read_text()
log = (flight / RUN / "events-reset.txt").read_text()
student = (LESSON / "student.md").read_text()
guide = (LESSON / "instructor.md").read_text()
bad = 0


def check(what, got, want):
    global bad
    bad += got != want
    print(f"{'ok  ' if got == want else 'FAIL'} {what}: {got}" + ("" if got == want else f", expected {want}"))


def where(col, value):
    return [int(r["cycle"]) for r in rows if r[col] == value]


def steps(i):
    out, last = [], 0
    for r in rows:
        if int(r[f"resets{i}"]) != last:
            last = int(r[f"resets{i}"])
            out.append(int(r["cycle"]))
    return out


# the table against the run's own summary
num = {k: int(v) for k, v in re.findall(r"(\w+)=(\d+)", summary)}
n = Counter(r["result"] for r in rows)
check("rows", len(rows), num["cycles"])
check("delivered", n["delivered"], num["useful"])
check("caught", n["caught"], num["detected"])
check("withheld", n["withheld"], num["late"])
check("wrong", num["wrong"], 0)
check("every cycle accounted for", sum(n.values()), num["cycles"])

# the table against the published trace of the same run
trace = open(flight / "opssat/datasets/r2u2/mystery/trace-flown.csv")
names = trace.readline().lstrip("# ").strip().split(",")
flown = [dict(zip(names, line.strip().split(","))) for line in trace]
for i in range(3):
    t = lambda sig: [int(r["cycle"]) for r in flown if r[f"{sig}{i}"] == "1"]
    check(f"copy {i} resets match the trace", steps(i), t("reset"))
    check(f"copy {i} tests match the trace", where(f"copy{i}", "TEST"), t("test"))
    check(f"copy {i} out from", where(f"copy{i}", "OUT")[:1], t("kept_out"))
MODES = ["VOTE", "COMPARE", "SELF-CHECK"]
check("modes match the trace", all(MODES[int(f["mode"])] == r["mode"] for r, f in zip(rows, flown)), True)
check("copies in use match the mode",
      all({"VOTE": "3", "COMPARE": "2", "SELF-CHECK": "1"}[r["mode"]] == r["copies_in_use"] for r in rows), True)

# the answer key against the table and the injected faults
faults = [int(x) for x in re.findall(r"FaultApplied : .* at cycle (\d+)", log)]
faults += [int(x) for x in re.findall(r"sent SIGKILL at the start of cycle (\d+)", log)]
check("faults injected at", sorted(faults), [60, 150, 300])
check("copy 1 lost", where("copy1", "LOST"), [62, 302])
check("copy 1 back in use after its first test", int(rows[63]["copies_in_use"]), 3)
check("copy 2 reset", steps(2), [153, 155, 157])
check("copy 2 out", where("copy2", "OUT")[0], 159)
check("caught cycles", where("result", "caught"), [300, 301, 302])
check("withheld cycles", where("result", "withheld"), [150])
check("idle cycles", where("result", "idle"), [303])

# the handout must not link to a page that shows the answers
check("handout links to answers", re.findall(r"\]\(([^)]*(?:mruspace|instructor|research|atchdog)[^)]*)\)", student), [])

key = guide.split("## Part 1: Questions and answers")[1].split("## About the data")[0]
answers = re.split(r"### Question \d+", key)[1:]
want = {1: [62], 2: [60, 61, 62], 3: [62, 63, 64], 4: [150, 153, 155, 157, 159],
        7: [300, 301, 302, 303, 304], 8: [394, 150, 300, 301, 302, 303]}
for q, nums in want.items():
    found = set(map(int, re.findall(r"\d+", answers[q - 1].split("**Answer:**")[1])))
    check(f"answer {q} has its numbers", [x for x in nums if x not in found], [])

# the same questions in both files, and no answers in the student handout
asked = re.findall(r"\*\*Ask:\*\* (.*)", key)
check("questions in the guide", len(asked), 13)
check("questions missing from the handout", [a for a in asked if a not in student], [])
leaks = [str(x) for x in (60, 61, 62, 63, 64, 150, 153, 155, 157, 159, 300, 301, 302, 303, 304, 394)
         if re.search(rf"\b{x}\b", student)]
check("answers found in the handout", leaks, [])
for name, text in (("student", student), ("guide", guide)):
    check(f"dashes or curly quotes in {name}", re.findall("[\u2013\u2014\u2018\u2019\u201c\u201d]", text), [])
print("PASS" if not bad else f"{bad} FAILED")
raise SystemExit(bool(bad))
