#!/usr/bin/env python3
"""Builds the lesson: the telemetry table from the flight log, and the web
pages and the Google Docs HTML from the two Markdown files.

  python3 tools/build.py [--flight ../flight]

Needs Python 3.10 or later and a clone of github.com/mruspace/flight."""
import argparse
import csv
import html
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LESSON = ROOT / "software-troubleshooting"
RUN = "opssat/results/2026-11-20-ops-sat-pretty-on-board-run4"
MODES = ["VOTE", "COMPARE", "SELF-CHECK"]
COLUMNS = ["cycle", "time_s", "copy0", "copy1", "copy2", "resets0", "resets1",
           "resets2", "copies_in_use", "mode", "result"]


def telemetry(log, cycles):
    """One row per cycle, from the events the manager logged. The fault
    injector's own events are left out: the manager never saw them."""
    ev = {}
    for name, text in re.findall(r"\(MruQuorum\.manager\) (\w+) : (.*)", log):
        m = re.search(r"[Rr]eplica (\d)", text)
        c = re.search(r"[Cc]ycle (\d+)", text)
        if c:
            ev.setdefault(int(c.group(1)), []).append((name, int(m.group(1)) if m else None, text))
    out, resets, mode = set(), [0, 0, 0], 0
    active = {0, 1, 2}
    rows = []
    for c in range(1, cycles + 1):
        in_use = len(active)
        status = ["OUT" if i in out else "OK" for i in range(3)]
        result = "delivered"
        for name, i, text in ev.get(c, []):
            if name == "ReplicaRetired":
                active.discard(i)
                status[i] = "LOST"
            elif name == "ReplicaReset":
                resets[i] += 1
                status[i] = "LOST"
            elif name == "AdmitRequested":
                status[i] = "TEST"
            elif name == "ReplicaAdmitted":
                active.add(i)
            elif name == "ResetsExhausted":
                out.add(i)
                status[i] = "OUT"
            elif name == "ModeChanged":
                mode = int(re.search(r"-> \w+ \((\d)\)", text).group(1))
            elif name == "DisagreementCaught":
                result = "caught"
            elif name == "CycleWithheld":
                result = "withheld"
        # one copy computes everything twice: a result on even cycles only
        if MODES[mode] == "SELF-CHECK" and c % 2:
            result = "idle"
        rows.append([c, f"{(c - 1) / 10:.1f}", *status, *resets, in_use, MODES[mode], result])
    return rows


# Links between the lesson's own files, as the web page serves them.
SITE = "https://cubesatsim.mru.space/lesson"
LINKS = {"student.md": SITE, "telemetry.csv": SITE + "/telemetry.csv"}

# Hidden until page.js runs, because the button needs it.
PRINT = '<span class="print" hidden> <span class="sep">&middot;</span> <button type="button">Print</button></span>'


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    return re.sub(r"\[(.+?)\]\((.+?)\)", lambda m: f'<a href="{LINKS.get(m[2], m[2])}">{m[1]}</a>', s)


def markdown(text, doc=False):
    """The small part of Markdown that the lesson uses."""
    out = []
    cell = ' style="border:1px solid #cfcfc7;padding:5pt;vertical-align:top"' if doc else ""
    if not doc:  # on the web page, the answer lines under a question are one text box
        text = re.sub(r"(?m)^____$(\n\n____$)*", lambda m: f"____{m[0].count('____')}", text)
    title = ""
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.split("\n")
        if m := re.match(r"(#+) (.*)", block):
            n, title = len(m.group(1)), m.group(2)
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
        elif block == "____":
            out.append(f"<p>{'_' * 76}</p>")
        elif m := re.fullmatch(r"____(\d+)", block):
            label = html.escape(title.split(":")[0])
            out.append(f'<textarea class="blank" rows="{m[1]}" aria-label="Answer to {label}"></textarea>')
        elif not doc and re.fullmatch(r"(\w+: _+\s*)+", block):
            out.append('<p class="fields">' + "".join(
                f'<label>{x}: <textarea class="line" rows="1"></textarea></label>' for x in re.findall(r"(\w+): _+", block)) + "</p>")
            out.append('<p class="hint">You can type your answers on this page and print it. '
                       "The page does not save or send them, so print before you close it.</p>")
        elif lines[0].startswith("- "):
            out.append("<ul>" + "".join(f"<li>{inline(x[2:])}</li>" for x in lines) + "</ul>")
        elif lines[0].startswith("|"):
            rows = [[c.strip() for c in x.strip("|").split("|")] for x in lines if not x.startswith("|---")]
            t = "<tr>" + "".join(f"<th{cell}>{inline(c)}</th>" for c in rows[0]) + "</tr>"
            for r in rows[1:]:
                t += "<tr>" + "".join(
                    f"<td{cell}>{inline(c)}</td>" if c or doc else
                    f'<td><textarea class="line" rows="1" aria-label="{html.escape(r[0] + " " + rows[0][i])}"></textarea></td>'
                    for i, c in enumerate(r)) + "</tr>"
            table = f'<table{" style=" + chr(34) + "border-collapse:collapse;width:100%" + chr(34) if doc else " class=" + chr(34) + "tbl" + chr(34)}>{t}</table>'
            out.append(table if doc else f'<div class="tbl-box">{table}</div>')
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


def page(title, body, description, nav):
    t = (ROOT / "web" / "template.html").read_text()
    for k, v in {"title": title, "description": description, "nav": nav, "body": body}.items():
        t = t.replace("{{" + k + "}}", v)
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--flight", default=str(ROOT.parent / "flight"))
    run = Path(ap.parse_args().flight) / RUN
    cycles = int(re.search(r"cycles=(\d+)", (run / "summary-reset.txt").read_text()).group(1))
    rows = telemetry((run / "events-reset.txt").read_text(), cycles)

    site = ROOT / "dist" / "web"
    docs = ROOT / "dist" / "docs"
    shutil.rmtree(site, ignore_errors=True)
    for d in (site / "fonts", site / "lesson", docs):
        d.mkdir(parents=True, exist_ok=True)
    for path in (LESSON / "telemetry.csv", site / "lesson" / "telemetry.csv"):
        with open(path, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(COLUMNS)
            w.writerows(rows)

    for name in ("student", "instructor"):
        text = (LESSON / f"{name}.md").read_text()
        (docs / f"{name}.html").write_text(
            f'<html><head><meta charset="utf-8"></head><body style="font-family:Arial;font-size:11pt">\n{markdown(text, doc=True)}\n</body></html>\n')
    data = '<a href="/lesson/telemetry.csv" download>Telemetry (CSV)</a>'
    (site / "lesson.html").write_text(page(
        "Software Troubleshooting Activity · Mru Aerospace", markdown((LESSON / "student.md").read_text()),
        "A classroom lesson on telling a frozen program from a crashed one, from satellite telemetry and on a CubeSatSim.",
        data + PRINT))
    (site / "lesson" / "instructor.html").write_text(page(
        "Software Troubleshooting Activity Guide · Mru Aerospace", markdown((LESSON / "instructor.md").read_text()),
        "Instructor guide with answers for the Software Troubleshooting Activity",
        data + ' <span class="sep">&middot;</span> <a href="/lesson">Student handout</a>' + PRINT))
    for f in [*(ROOT / "web" / "fonts").iterdir()]:
        (site / "fonts" / f.name).write_bytes(f.read_bytes())
    for f in ("style.css", "page.js", "mark-light.gif", "_headers"):
        (site / f).write_bytes((ROOT / "web" / f).read_bytes())
    print(f"built {len(rows)} rows, 2 pages, 2 docs")


if __name__ == "__main__":
    main()
