#!/usr/bin/env python3
"""Global Antigravity time, token, and USD cost breakdown reporter.
Reads ~/.gemini/antigravity-cli/brain/<id>/.system_generated/logs/transcript.jsonl
for the root conversation and all its spawned subagents, swarm workers, and workflow agents.

Usage:
  python3 ~/.gemini/config/plugins/mrcertis-stack/scripts/agy-usage-report.py <conversation-id>
  python3 ~/.gemini/config/plugins/mrcertis-stack/scripts/agy-usage-report.py --selftest
"""

from __future__ import annotations

import collections
import datetime as dt
import json
from pathlib import Path
import re
import sys
import tempfile

BRAIN_DIR = Path.home() / ".gemini" / "antigravity-cli" / "brain"

# Official Antigravity pricing per 1,000,000 tokens (USD):
# input_tokens in transcript.jsonl is strictly uncached input; cache_read_tokens is cached input.
MODEL_FAMILIES: dict[str, dict] = {
    "helium": {
        "label": "Gemini Helium",
        "in_per_1m": 1.50,
        "out_per_1m": 7.50,
        "cache_per_1m": 0.075,
    },
    "hydrogen": {
        "label": "Gemini 4 Hydrogen",
        "in_per_1m": 1.50,
        "out_per_1m": 7.50,
        "cache_per_1m": 0.075,
    },
    "neon": {
        "label": "Gemini 4 Neon",
        "in_per_1m": 3.00,
        "out_per_1m": 15.00,
        "cache_per_1m": 0.15,
    },
    "carbon": {
        "label": "Gemini 4 Carbon",
        "in_per_1m": 4.00,
        "out_per_1m": 20.00,
        "cache_per_1m": 0.20,
    },
}


def detect_family(model_name: str | None) -> str:
    m = (model_name or "").lower()
    if "helium" in m:
        return "helium"
    if "hydrogen" in m or "flash" in m:
        return "hydrogen"
    if "carbon" in m:
        return "carbon"
    return "neon"


def calc_turn_cost(family: str, inp: int, out: int, cache: int) -> tuple[float, float, float, float]:
    rates = MODEL_FAMILIES[family]
    c_in = (inp / 1_000_000.0) * rates["in_per_1m"]
    c_out = (out / 1_000_000.0) * rates["out_per_1m"]
    c_cache = (cache / 1_000_000.0) * rates["cache_per_1m"]
    return c_in, c_out, c_cache, (c_in + c_out + c_cache)


def parse_ts(val: str | None) -> dt.datetime | None:
    if not val or not isinstance(val, str):
        return None
    try:
        return dt.datetime.fromisoformat(val.replace("Z", "+00:00"))
    except ValueError:
        return None


def fmt_duration(seconds: float) -> str:
    sec = max(0, int(round(seconds)))
    m, s = divmod(sec, 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h}h {m:02d}m {s:02d}s"
    if m:
        return f"{m}m {s:02d}s"
    return f"{s}s"


def fmt_num(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def fmt_usd(val: float) -> str:
    if val > 0 and val < 0.01:
        return f"${val:.3f}".replace(".", ",")
    return f"${val:.2f}".replace(".", ",")


def fmt_rate(val: float) -> str:
    if round(val * 100, 4) != round(val * 100):
        return f"${val:.3f}".replace(".", ",")
    return f"${val:.2f}".replace(".", ",")


def infer_subagent_hint(first_prompt: str) -> str:
    m_role = re.search(r"\b(?:role|agent)\s*[:=]\s*[\"']?([a-z][a-z0-9_-]{1,32})[\"']?", first_prompt, re.I)
    if m_role:
        return f"Subagent: {m_role.group(1).lower()}"
    return "Subagent"


def role_bucket(role: str) -> str:
    if role.startswith("Main"):
        return "Контроллер (Main)"
    if role.startswith("Swarm:"):
        return "Рой / ревью и кодинг (Swarm)"
    if role.startswith("Workflow:"):
        return "Воркфлоу / ревью (Workflow)"
    return "Субагенты (Subagents)"


def analyze_transcript(conv_id: str, role: str = "Main session") -> tuple[dict, list[tuple[str, str]]]:
    tpath = BRAIN_DIR / conv_id / ".system_generated" / "logs" / "transcript.jsonl"
    children: list[tuple[str, str]] = []
    seen_children: set[str] = {conv_id}

    empty_by_fam = lambda: {
        k: {"inp": 0, "out": 0, "cache": 0, "c_in": 0.0, "c_out": 0.0, "c_cache": 0.0, "c_tot": 0.0}
        for k in MODEL_FAMILIES
    }

    if not tpath.is_file():
        return {
            "id": conv_id,
            "role": role,
            "models": [],
            "input_tokens": 0,
            "cache_read_tokens": 0,
            "output_tokens": 0,
            "c_in": 0.0,
            "c_out": 0.0,
            "c_cache": 0.0,
            "c_tot": 0.0,
            "by_family": empty_by_fam(),
            "turns": 0,
            "duration_s": 0.0,
            "first_ts": None,
            "missing": True,
        }, []

    models: set[str] = set()
    inp = 0
    cache = 0
    out = 0
    c_in_sum = 0.0
    c_out_sum = 0.0
    c_cache_sum = 0.0
    turns = 0
    by_fam = empty_by_fam()
    first_ts: dt.datetime | None = None
    last_ts: dt.datetime | None = None
    first_user_prompt = ""
    last_model_seen: str | None = None

    swarm_members_path = BRAIN_DIR / conv_id / ".system_generated" / "swarm" / "members.json"
    if swarm_members_path.is_file():
        try:
            swarm_data = json.loads(swarm_members_path.read_text(encoding="utf-8", errors="replace"))
        except json.JSONDecodeError:
            swarm_data = {}
        members = swarm_data.get("members") if isinstance(swarm_data, dict) else None
        if isinstance(members, dict):
            for mname, minfo in members.items():
                if not isinstance(minfo, dict):
                    continue
                if mname == "coordinator" or minfo.get("role") == "coordinator":
                    continue
                cid = minfo.get("conversation_id")
                if isinstance(cid, str) and cid not in seen_children and (BRAIN_DIR / cid / ".system_generated" / "logs" / "transcript.jsonl").is_file():
                    seen_children.add(cid)
                    children.append((cid, f"Swarm: {mname}"))

    for raw_line in tpath.read_text(encoding="utf-8", errors="replace").splitlines():
        if not raw_line.strip():
            continue
        try:
            row = json.loads(raw_line)
        except json.JSONDecodeError:
            continue

        if not first_user_prompt and row.get("type") == "USER_INPUT":
            first_user_prompt = str(row.get("content") or "")[:1500]

        ts = parse_ts(row.get("created_at"))
        if ts:
            if first_ts is None or ts < first_ts:
                first_ts = ts
            if last_ts is None or ts > last_ts:
                last_ts = ts

        if isinstance(row.get("model"), str) and row["model"]:
            last_model_seen = row["model"]
            models.add(last_model_seen)

        has_tok = any(isinstance(row.get(k), int) for k in ("input_tokens", "cache_read_tokens", "output_tokens"))
        if has_tok:
            r_in = row["input_tokens"] if isinstance(row.get("input_tokens"), int) else 0
            r_cache = row["cache_read_tokens"] if isinstance(row.get("cache_read_tokens"), int) else 0
            r_out = row["output_tokens"] if isinstance(row.get("output_tokens"), int) else 0
            if isinstance(row.get("input_tokens"), int):
                turns += 1
            inp += r_in
            cache += r_cache
            out += r_out

            fam = detect_family(row.get("model") or last_model_seen)
            ci, co, cc, ct = calc_turn_cost(fam, r_in, r_out, r_cache)
            c_in_sum += ci
            c_out_sum += co
            c_cache_sum += cc
            bf = by_fam[fam]
            bf["inp"] += r_in
            bf["out"] += r_out
            bf["cache"] += r_cache
            bf["c_in"] += ci
            bf["c_out"] += co
            bf["c_cache"] += cc
            bf["c_tot"] += ct

        # Only match genuine invoke_subagent tool responses (type == GENERIC starting with Created At:)
        content_str = row.get("content") if isinstance(row.get("content"), str) else ""
        if row.get("type") == "GENERIC" and content_str.startswith("Created At:") and "\nCreated the following subagent:\n" in content_str:
            for cid in re.findall(r'Created the following subagent:\s*\{\s*"conversationId"\s*:\s*"([0-9a-f-]{36})"', content_str):
                if cid not in seen_children and (BRAIN_DIR / cid / ".system_generated" / "logs" / "transcript.jsonl").is_file():
                    seen_children.add(cid)
                    children.append((cid, "Subagent"))
        # Fallback: match swarm tool "added" JSON responses in transcript.jsonl if members.json is absent/incomplete
        if row.get("type") == "GENERIC" and content_str.startswith("Created At:") and '"added"' in content_str and '"conversation_id"' in content_str:
            for blob in re.findall(r'\{[^{}]*"status"\s*:\s*"added"[^{}]*\}', content_str):
                cid = None
                wname = "worker"
                try:
                    parsed_blob = json.loads(blob)
                    if isinstance(parsed_blob, dict):
                        cid = parsed_blob.get("conversation_id")
                        if isinstance(parsed_blob.get("name"), str) and parsed_blob["name"].strip():
                            wname = parsed_blob["name"].strip()
                except json.JSONDecodeError:
                    m_cid = re.search(r'"conversation_id"\s*:\s*"([0-9a-f-]{36})"', blob)
                    m_name = re.search(r'"name"\s*:\s*"([^"]+)"', blob)
                    cid = m_cid.group(1) if m_cid else None
                    if m_name:
                        wname = m_name.group(1).strip() or "worker"
                if isinstance(cid, str) and cid not in seen_children and (BRAIN_DIR / cid / ".system_generated" / "logs" / "transcript.jsonl").is_file():
                    seen_children.add(cid)
                    children.append((cid, f"Swarm: {wname}"))

    tasks_dir = BRAIN_DIR / conv_id / ".system_generated" / "tasks"
    if tasks_dir.is_dir():
        for log_file in sorted(tasks_dir.glob("*.log")):
            content = log_file.read_text(encoding="utf-8", errors="replace")
            for line in content.splitlines():
                m = re.search(r"\[agent:[^\]]+\]\s+([^:]+):\s+\w+\s+\(([0-9a-f-]{36})\)", line)
                if m:
                    rname, cid = m.group(1).strip(), m.group(2)
                    if cid not in seen_children and (BRAIN_DIR / cid / ".system_generated" / "logs" / "transcript.jsonl").is_file():
                        seen_children.add(cid)
                        children.append((cid, f"Workflow: {rname}"))

    resolved_role = infer_subagent_hint(first_user_prompt) if (role == "Subagent" and first_user_prompt) else role
    duration = (last_ts - first_ts).total_seconds() if (first_ts and last_ts) else 0.0
    return {
        "id": conv_id,
        "role": resolved_role,
        "models": sorted(models),
        "input_tokens": inp,
        "cache_read_tokens": cache,
        "output_tokens": out,
        "c_in": c_in_sum,
        "c_out": c_out_sum,
        "c_cache": c_cache_sum,
        "c_tot": c_in_sum + c_out_sum + c_cache_sum,
        "by_family": by_fam,
        "turns": turns,
        "duration_s": duration,
        "first_ts": first_ts,
        "missing": False,
    }, children


def selftest() -> int:
    global BRAIN_DIR
    assert abs(calc_turn_cost("helium", 1_000_000, 1_000_000, 1_000_000)[3] - 9.075) < 1e-9
    assert abs(calc_turn_cost("hydrogen", 1_000_000, 1_000_000, 1_000_000)[3] - 9.075) < 1e-9
    assert abs(calc_turn_cost("neon", 1_000_000, 1_000_000, 1_000_000)[3] - 18.15) < 1e-9
    assert abs(calc_turn_cost("carbon", 1_000_000, 1_000_000, 1_000_000)[3] - 24.20) < 1e-9
    assert detect_family("gemini-helium-xhigh") == "helium"
    assert detect_family("gemini-4-hydrogen-tiered-high") == "hydrogen"
    assert detect_family("gemini-4-neon-high") == "neon"
    assert detect_family("gemini-4-carbon-high") == "carbon"
    assert infer_subagent_hint("role: scout\nFind references") == "Subagent: scout"
    assert infer_subagent_hint("Inspect repository layout") == "Subagent"
    assert role_bucket("Swarm: neon-implementer") == "Рой / ревью и кодинг (Swarm)"
    orig_brain = BRAIN_DIR
    try:
        with tempfile.TemporaryDirectory(prefix="agy-usage-selftest-") as tmp:
            BRAIN_DIR = Path(tmp)
            root_id = "11111111-1111-1111-1111-111111111111"
            worker_id = "22222222-2222-2222-2222-222222222222"
            root_logs = BRAIN_DIR / root_id / ".system_generated" / "logs"
            root_swarm = BRAIN_DIR / root_id / ".system_generated" / "swarm"
            worker_logs = BRAIN_DIR / worker_id / ".system_generated" / "logs"
            root_logs.mkdir(parents=True)
            root_swarm.mkdir(parents=True)
            worker_logs.mkdir(parents=True)
            (root_logs / "transcript.jsonl").write_text(
                json.dumps({"created_at": "2026-12-02T10:00:00Z", "model": "gemini-4-carbon-high", "input_tokens": 1000, "output_tokens": 200, "cache_read_tokens": 500}) + "\n",
                encoding="utf-8",
            )
            (worker_logs / "transcript.jsonl").write_text(
                json.dumps({"created_at": "2026-12-02T10:00:05Z", "model": "gemini-4-neon-medium", "input_tokens": 2000, "output_tokens": 400, "cache_read_tokens": 1000}) + "\n",
                encoding="utf-8",
            )
            (root_swarm / "members.json").write_text(
                json.dumps({
                    "members": {
                        "coordinator": {"conversation_id": root_id, "role": "coordinator"},
                        "neon-implementer": {"conversation_id": worker_id, "role": "worker"},
                    }
                }),
                encoding="utf-8",
            )
            _, children = analyze_transcript(root_id, "Main session")
            assert children == [(worker_id, "Swarm: neon-implementer")], f"unexpected swarm children: {children}"
    finally:
        BRAIN_DIR = orig_brain
    print("selftest: ok")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["--selftest"]:
        return selftest()
    if not args:
        print("Usage: python3 ~/.gemini/config/plugins/mrcertis-stack/scripts/agy-usage-report.py <conversation-id>", file=sys.stderr)
        return 2

    root_id = args[0].strip()
    root_stat, root_children = analyze_transcript(root_id, "Main session")
    root_start = root_stat.get("first_ts")

    rows: list[dict] = [root_stat]
    visited: set[str] = {root_id}
    queue: list[tuple[str, str]] = list(root_children)

    while queue:
        cid, role = queue.pop(0)
        if cid in visited:
            continue
        visited.add(cid)
        stat, children = analyze_transcript(cid, role)
        # Filter out older historical sessions whose logs were merely inspected via bash
        c_start = stat.get("first_ts")
        if root_start and c_start and (root_start - c_start).total_seconds() > 60:
            continue
        rows.append(stat)
        for ch in children:
            if ch[0] not in visited:
                queue.append(ch)

    tot_in = sum(r["input_tokens"] for r in rows)
    tot_cache = sum(r["cache_read_tokens"] for r in rows)
    tot_out = sum(r["output_tokens"] for r in rows)
    tot_cin = sum(r["c_in"] for r in rows)
    tot_cout = sum(r["c_out"] for r in rows)
    tot_ccache = sum(r["c_cache"] for r in rows)
    tot_cost = sum(r["c_tot"] for r in rows)
    tot_turns = sum(r["turns"] for r in rows)

    print("#### 1. Сводка стоимости по моделям (за 1 млн токенов: Вход / Выход / Кэш)")
    print("| Модель | Тариф за 1М | Входные токены ($) | Выходные токены ($) | Кэшированный ввод ($) | Итого $ | Доля |")
    print("|---|---|---:|---:|---:|---:|---:|")
    for fam_key in ("helium", "hydrogen", "neon", "carbon"):
        info = MODEL_FAMILIES[fam_key]
        f_in = sum(r["by_family"][fam_key]["inp"] for r in rows)
        f_out = sum(r["by_family"][fam_key]["out"] for r in rows)
        f_cache = sum(r["by_family"][fam_key]["cache"] for r in rows)
        if f_in == 0 and f_out == 0 and f_cache == 0:
            continue
        fc_in = sum(r["by_family"][fam_key]["c_in"] for r in rows)
        fc_out = sum(r["by_family"][fam_key]["c_out"] for r in rows)
        fc_cache = sum(r["by_family"][fam_key]["c_cache"] for r in rows)
        fc_tot = sum(r["by_family"][fam_key]["c_tot"] for r in rows)
        share = f"{(100.0 * fc_tot / tot_cost):.1f}%".replace(".", ",") if tot_cost > 0 else "0%"
        tariff_str = f"{fmt_rate(info['in_per_1m'])} / {fmt_rate(info['out_per_1m'])} / {fmt_rate(info['cache_per_1m'])}"
        print(
            f"| **{info['label']}** | {tariff_str} | "
            f"{fmt_num(f_in)} ({fmt_usd(fc_in)}) | "
            f"{fmt_num(f_out)} ({fmt_usd(fc_out)}) | "
            f"{fmt_num(f_cache)} ({fmt_usd(fc_cache)}) | "
            f"**{fmt_usd(fc_tot)}** | {share} |"
        )
    print(
        f"| **Итого (все модели)** | — | "
        f"**{fmt_num(tot_in)} ({fmt_usd(tot_cin)})** | "
        f"**{fmt_num(tot_out)} ({fmt_usd(tot_cout)})** | "
        f"**{fmt_num(tot_cache)} ({fmt_usd(tot_ccache)})** | "
        f"**{fmt_usd(tot_cost)}** | **100%** |"
    )

    if len(rows) > 1:
        buckets: dict[str, dict] = collections.defaultdict(
            lambda: {"cnt": 0, "turns": 0, "cin": 0.0, "cout": 0.0, "ccache": 0.0, "ctot": 0.0}
        )
        for r in rows:
            b = buckets[role_bucket(r["role"])]
            b["cnt"] += 1
            b["turns"] += r["turns"]
            b["cin"] += r["c_in"]
            b["cout"] += r["c_out"]
            b["ccache"] += r["c_cache"]
            b["ctot"] += r["c_tot"]
        print("\n#### 2. Распределение бюджета по этапам")
        print("| Этап / роль | Агентов | Шагов | Вход $ | Выход $ | Кэш $ | Итого $ | Доля |")
        print("|---|---:|---:|---:|---:|---:|---:|---:|")
        for bname in ("Контроллер (Main)", "Субагенты (Subagents)", "Рой / ревью и кодинг (Swarm)", "Воркфлоу / ревью (Workflow)"):
            if bname not in buckets:
                continue
            b = buckets[bname]
            share = f"{(100.0 * b['ctot'] / tot_cost):.1f}%".replace(".", ",") if tot_cost > 0 else "0%"
            print(
                f"| {bname} | {b['cnt']} | {b['turns']} | {fmt_usd(b['cin'])} | "
                f"{fmt_usd(b['cout'])} | {fmt_usd(b['ccache'])} | **{fmt_usd(b['ctot'])}** | {share} |"
            )

    print("\n#### 3. Детально по каждому агенту")
    print("| Задача / агент | Модель | Время | Шагов | Входные токены ($) | Выходные токены ($) | Кэшированный ввод ($) | Итого $ |")
    print("|---|---|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        m_str = ", ".join(r["models"]) or "—"
        print(
            f"| {r['role']} (`{r['id'][:8]}`) | {m_str} | {fmt_duration(r['duration_s'])} | {r['turns']} | "
            f"{fmt_num(r['input_tokens'])} ({fmt_usd(r['c_in'])}) | "
            f"{fmt_num(r['output_tokens'])} ({fmt_usd(r['c_out'])}) | "
            f"{fmt_num(r['cache_read_tokens'])} ({fmt_usd(r['c_cache'])}) | "
            f"**{fmt_usd(r['c_tot'])}** |"
        )
    print(
        f"| **Итого (все агенты)** | — | — | **{tot_turns}** | "
        f"**{fmt_num(tot_in)} ({fmt_usd(tot_cin)})** | "
        f"**{fmt_num(tot_out)} ({fmt_usd(tot_cout)})** | "
        f"**{fmt_num(tot_cache)} ({fmt_usd(tot_ccache)})** | "
        f"**{fmt_usd(tot_cost)}** |"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
