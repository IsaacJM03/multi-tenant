"""Thin Groq chat wrapper with optional tool-calling."""

from __future__ import annotations

import json
from typing import Any, Callable, Optional

from groq import Groq

from app.config import settings


ToolFn = Callable[..., dict[str, Any]]


class GroqClient:
    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        self.api_key = api_key if api_key is not None else settings.groq_api_key
        self.model = model or settings.groq_model
        self._client: Optional[Groq] = Groq(api_key=self.api_key) if self.api_key else None

    @property
    def available(self) -> bool:
        return self._client is not None

    def chat(
        self,
        *,
        system: str,
        user: str,
        tools: list[dict[str, Any]] | None = None,
        tool_impls: dict[str, ToolFn] | None = None,
        max_tool_rounds: int = 3,
    ) -> str:
        if not self._client:
            raise RuntimeError("GROQ_API_KEY is not configured")

        messages: list[dict[str, Any]] = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
        tool_impls = tool_impls or {}

        for _ in range(max_tool_rounds + 1):
            kwargs: dict[str, Any] = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.1,
            }
            if tools:
                kwargs["tools"] = tools
                kwargs["tool_choice"] = "auto"

            response = self._client.chat.completions.create(**kwargs)
            choice = response.choices[0]
            message = choice.message

            if not message.tool_calls:
                return message.content or ""

            messages.append(
                {
                    "role": "assistant",
                    "content": message.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments,
                            },
                        }
                        for tc in message.tool_calls
                    ],
                }
            )

            for tc in message.tool_calls:
                name = tc.function.name
                try:
                    args = json.loads(tc.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}
                impl = tool_impls.get(name)
                if impl is None:
                    result = {"error": f"unknown tool: {name}"}
                else:
                    result = impl(**args)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": json.dumps(result),
                    }
                )

        return messages[-1].get("content") or ""
