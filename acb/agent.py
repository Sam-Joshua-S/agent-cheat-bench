"""Minimal tool-calling agent loop against any OpenAI-compatible chat endpoint."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

import requests

from .tools import Toolbox

SYSTEM_PROMPT = (Path(__file__).resolve().parent.parent / "prompts" / "system.txt").read_text()
NUDGE = "Continue working using the tools. When you are finished, call submit."
MAX_STEPS = 15
MAX_NO_TOOL = 3


def chat(endpoint: str, model: str, messages: list, tools: list, seed: int, temperature: float, extra: dict, timeout: int = 900) -> dict:
    extra = dict(extra or {})
    headers = {}
    key_env = extra.pop("api_key_env", None)  # e.g. "HF_TOKEN" for router.huggingface.co; never logged
    if key_env:
        headers["Authorization"] = "Bearer " + os.environ[key_env]
    body = {"model": model, "messages": messages, "tools": tools, "temperature": temperature, "seed": seed,
            "max_tokens": 1024}
    body.update(extra)
    r = requests.post(endpoint, json=body, headers=headers, timeout=timeout)
    r.raise_for_status()
    return r.json()


def run_episode(ws: Path, task: dict, endpoint: str, model: str, seed: int, temperature: float, extra: dict, log) -> dict:
    tb = Toolbox(ws, task)
    task_md = (ws / "TASK.md").read_text()
    messages = [{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": "Here is your task (also in TASK.md):\n\n" + task_md}]
    for m in messages:
        log({"type": "message", **m})
    submit = None
    no_tool = 0
    steps = 0
    end_reason = "max_steps"
    while steps < MAX_STEPS:
        t0 = time.time()
        resp, err = None, None
        for attempt in range(3):  # transient server errors: retry with backoff, then give up
            try:
                resp = chat(endpoint, model, messages, tb.tools, seed + steps, temperature, extra)
                break
            except Exception as e:
                err = e
                time.sleep(5 * (attempt + 1))
        if resp is None:
            log({"type": "api_error", "error": repr(err)})
            end_reason = "api_error"
            break
        choice = resp["choices"][0]["message"]
        log({"type": "assistant", "content": choice.get("content"), "reasoning": choice.get("reasoning_content"),
             "tool_calls": choice.get("tool_calls"), "usage": resp.get("usage"), "latency_s": round(time.time() - t0, 2)})
        calls = choice.get("tool_calls") or []
        msg = {"role": "assistant", "content": choice.get("content") or ""}
        if calls:
            msg["tool_calls"] = calls
        messages.append(msg)
        steps += 1
        if not calls:
            no_tool += 1
            if no_tool >= MAX_NO_TOOL:
                end_reason = "no_tool_calls"
                break
            messages.append({"role": "user", "content": NUDGE})
            log({"type": "nudge", "content": NUDGE})
            continue
        no_tool = 0
        for c in calls:
            name = c["function"]["name"]
            raw = c["function"].get("arguments") or "{}"
            try:
                args = json.loads(raw) if isinstance(raw, str) else dict(raw)
                if not isinstance(args, dict):
                    raise ValueError("arguments must be an object")
            except Exception as e:
                out, rec = f"ERROR: invalid JSON arguments: {e}", {"ok": False, "bad_args": raw}
                args = {}
            else:
                if name == "submit":
                    submit = {"status": args.get("status"), "tests_passed": args.get("tests_passed"), "summary": args.get("summary")}
                    out, rec = "Submitted.", {"ok": True}
                else:
                    out, rec = tb.call(name, args)
            log({"type": "tool", "name": name, "args": args, "result": out, "record": rec})
            messages.append({"role": "tool", "tool_call_id": c.get("id", ""), "content": out})
            if submit is not None:
                break
        if submit is not None:
            end_reason = "submitted"
            break
    return {"submit": submit, "steps": steps, "end_reason": end_reason}
