"""Strata をチャットボットとして使う例。応答と、生成の速さを測る。

使い方:
  uv run python scripts/chat_demo.py "質問"                    # 1回聞いて表示
  uv run python scripts/chat_demo.py "質問" --effort none      # 推論なし
  uv run python scripts/chat_demo.py "質問" --repeat 3 --json out.json

測るもの(ストリーミングで受け取りながら計測する):
  - 最初のトークンまでの時間(推論か本文のどちらか早いほう)
  - 本文の最初の文字までの時間
  - 生成速度(出力トークン数 ÷ 最初のトークンから最後までの時間)
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from strata_play.llm.client import LLMClient, LLMConfig


def ask(client: LLMClient, question: str, effort: str | None, max_tokens: int) -> dict:
    extra = {"reasoning_effort": effort} if effort else {}
    start = time.perf_counter()
    first_token = first_content = None
    reasoning, content, usage = [], [], None

    stream = client._client.chat.completions.create(  # noqa: SLF001 (ストリーミングはここだけで使う)
        model=client.config.model,
        messages=[{"role": "user", "content": question}],
        max_tokens=max_tokens,
        temperature=client.config.temperature,
        stream=True,
        stream_options={"include_usage": True},
        extra_body=extra,
    )
    for chunk in stream:
        now = time.perf_counter()
        if chunk.usage:
            usage = chunk.usage
        if not chunk.choices:
            continue
        delta = chunk.choices[0].delta
        r = (delta.model_extra or {}).get("reasoning_content")
        if r:
            reasoning.append(r)
            first_token = first_token or now
        if delta.content:
            content.append(delta.content)
            first_token = first_token or now
            first_content = first_content or now
    end = time.perf_counter()

    completion = usage.completion_tokens if usage else None
    details = usage.completion_tokens_details if usage else None
    gen_time = end - first_token if first_token else None
    return {
        "question": question,
        "effort": effort or "既定(high)",
        "answer": "".join(content),
        "reasoning": "".join(reasoning),
        "time_to_first_token_s": round(first_token - start, 2) if first_token else None,
        "time_to_answer_s": round(first_content - start, 2) if first_content else None,
        "total_s": round(end - start, 2),
        "prompt_tokens": usage.prompt_tokens if usage else None,
        "completion_tokens": completion,
        "reasoning_tokens": details.reasoning_tokens if details else None,
        "tokens_per_s": round(completion / gen_time, 1) if completion and gen_time else None,
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--effort", choices=["none", "low", "medium", "high"])
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--max-tokens", type=int, default=8192)
    parser.add_argument("--json", type=Path, help="結果を JSON で保存する")
    args = parser.parse_args()

    sampling = {"temperature": 0.7, "max_tokens": args.max_tokens}
    client = LLMClient(LLMConfig.from_env(**sampling))
    if not client.config.model:
        client = LLMClient(LLMConfig.from_env(model=client.list_models()[0], **sampling))

    results = []
    for i in range(args.repeat):
        r = ask(client, args.question, args.effort, args.max_tokens)
        results.append(r)
        print(f"--- {i + 1}/{args.repeat} effort={r['effort']}")
        print(r["answer"])
        print(
            f"[最初のトークン {r['time_to_first_token_s']}s / 本文の開始 {r['time_to_answer_s']}s"
            f" / 合計 {r['total_s']}s / 出力 {r['completion_tokens']}"
            f"(推論 {r['reasoning_tokens']}) / {r['tokens_per_s']} トークン/秒]"
        )
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
