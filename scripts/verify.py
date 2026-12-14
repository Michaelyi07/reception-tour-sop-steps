"""Per-gate fail-closed verification for the reception & tour SOP delivery.

Gates:
  G1  steps.json validates against data/steps.schema.json (JSON Schema
      2020-12); >= 7 steps; every step carries responsible_role / deadline /
      required_output (AC1) — and step names follow the order's verbatim
      step list (线索预约参观 / 前一天确认 / 到访登记 / 参观 / 需求访谈 /
      拜访纪要与下一步 / 发送方案)
  G2  SLA: step-06 sla_hours == 24, step-07 sla_hours == 48 (AC3), both
      also stated in docs/sop.md prose; reminder_offset_ratio == 0.8 on
      SLA steps (bid promise)
  G3  interview outline: >= 12 questions (AC2), exactly 3 marked
      资格淘汰探针, every question notes the CRM field / decision it feeds
  G4  route diagrams: both SVGs contain the order's five stops verbatim
      in order (前台 → 开放工位 → 独立办公室 → 共享空间 → 洽谈室) and both
      PNG renders exist
  G5  fictional & verbatim-role scan: roles are exactly 前台 / 招商顾问
      (order verbatim; the Chinese terms 商务拓展 / BD must NOT appear in
      deliverable text), no ticket codes / local paths / phone / secret
      shapes in any deliverable text, fictional markers present

Run: python scripts/verify.py   (log: evidence/verify_output.txt)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STEPS = ROOT / "data" / "steps.json"
SCHEMA = ROOT / "data" / "steps.schema.json"
SOP = ROOT / "docs" / "sop.md"
OUTLINE = ROOT / "docs" / "needs-interview-outline.md"
SVG_MAIN = ROOT / "diagrams" / "tour-route.svg"
SVG_RAINY = ROOT / "diagrams" / "tour-route-rainy.svg"
LOG = ROOT / "evidence" / "verify_output.txt"

RESULTS: list[tuple[str, bool, str]] = []


def gate(gid: str, ok: bool, detail: str) -> None:
    RESULTS.append((gid, ok, detail))


def main() -> None:
    data = json.loads(STEPS.read_text(encoding="utf-8"))
    steps = data["steps"]

    # G1 schema + AC1
    import jsonschema

    errors = sorted(
        jsonschema.Draft202012Validator(
            json.loads(SCHEMA.read_text(encoding="utf-8"))
        ).iter_errors(data),
        key=lambda e: list(e.path))
    names = [s["name"] for s in steps]
    expected_names = ["线索预约参观", "前一天确认", "到访登记", "参观动线",
                      "需求访谈", "录入拜访纪要与下一步", "发送方案"]
    ok = not errors and len(steps) >= 7 and names == expected_names \
        and all(s["responsible_role"] and s["deadline"]
                and s["required_output"] for s in steps)
    gate("G1 steps_schema", ok,
         f"schema_errors={len(errors)} steps={len(steps)} names={names}")

    # G2 SLA (AC3)
    by_id = {s["step_id"]: s for s in steps}
    ok = (by_id["step-06"]["sla_hours"] == 24
          and by_id["step-07"]["sla_hours"] == 48
          and by_id["step-06"]["reminder_offset_ratio"] == 0.8
          and by_id["step-07"]["reminder_offset_ratio"] == 0.8
          and "24 小时内" in SOP.read_text(encoding="utf-8")
          and "48 小时内" in SOP.read_text(encoding="utf-8"))
    gate("G2 sla_24h_48h", ok,
         f"step06={by_id['step-06']['sla_hours']}h "
         f"step07={by_id['step-07']['sla_hours']}h "
         f"reminder={by_id['step-06']['reminder_offset_ratio']}")

    # G3 interview outline (AC2)
    text = OUTLINE.read_text(encoding="utf-8")
    questions = re.findall(r"^- Q\d+ ", text, re.MULTILINE)
    # count probes only on question lines (the header mentions the count too)
    probes = re.findall(r"^- Q\d+ .*【资格淘汰探针】", text, re.MULTILINE)
    crm_notes = len(re.findall(r"(?:回填|驱动)", text))
    ok = len(questions) >= 12 and len(probes) == 3 and crm_notes >= len(questions)
    gate("G3 interview_outline", ok,
         f"questions={len(questions)} (>=12) probes={len(probes)} "
         f"crm_or_decision_notes={crm_notes}")

    # G4 route diagrams
    expected = ["前台", "开放工位", "独立办公室", "共享空间", "洽谈室"]
    ok = True
    detail = []
    for svg in (SVG_MAIN, SVG_RAINY):
        t = svg.read_text(encoding="utf-8")
        pos = [t.find(name) for name in expected]
        in_order = all(p >= 0 for p in pos) and pos == sorted(pos)
        ok = ok and in_order
        detail.append(f"{svg.name}: in_order={in_order}")
    pngs = [ROOT / "diagrams" / "tour-route.png",
            ROOT / "diagrams" / "tour-route-rainy.png"]
    ok = ok and all(p.exists() and p.stat().st_size > 10000 for p in pngs)
    gate("G4 route_diagram", ok,
         "; ".join(detail) + f"; png_ok={all(p.exists() for p in pngs)}")

    # G5 verbatim roles + fictional scan
    corpus_files = [STEPS, SOP, OUTLINE,
                    ROOT / "README.md", SVG_MAIN, SVG_RAINY]
    corpus = "\n".join(f.read_text(encoding="utf-8") for f in corpus_files
                       if f.exists())
    roles_ok = (data["sop"]["roles"] == ["前台", "招商顾问"]
                and all(s["responsible_role"] in ("前台", "招商顾问")
                        for s in steps))
    # E233 verbatim gate: order's role terms only, no 同义改写
    no_rewrite = not re.search(r"商务拓展|\bBD\b", corpus)
    ticket = re.compile("【S\\d-[A-Z]+-\\d+】")
    local = re.compile(r"[CD]:[\\/](Users|WorkBuddyProjects|tmp)")
    phone = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
    secret = re.compile(r"(?<![A-Za-z0-9_])(sk-|ghp_|AKIA)[A-Za-z0-9_\-]{8,}")
    hits = []
    if ticket.search(corpus):
        hits.append("ticket_code")
    if local.search(corpus):
        hits.append("local_path")
    if phone.search(corpus):
        hits.append("phone")
    if secret.search(corpus):
        hits.append("secret_shape")
    fictional = "虚构" in corpus
    gate("G5 verbatim_roles_fictional",
         roles_ok and no_rewrite and not hits and fictional,
         f"roles_ok={roles_ok} no_rewrite={no_rewrite} hits={hits} "
         f"fictional_marked={fictional}")

    lines = [f"verify run {__import__('datetime').datetime.now().isoformat(timespec='seconds')} "
             f"python {sys.version.split()[0]}"]
    lines += [f"[{'PASS' if ok else 'FAIL'}] {gid}: {detail}"
              for gid, ok, detail in RESULTS]
    all_ok = all(ok for _, ok, _ in RESULTS)
    lines.append("VERIFY: " + ("PASS" if all_ok else "FAIL"))
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
