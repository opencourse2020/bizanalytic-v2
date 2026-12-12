import json
import os
from http.client import HTTPSConnection
from typing import Protocol

from apps.analytics.evidence import encode

from .claims import choices, fallback, render, schema, validate
from .policy import SYSTEM, VERSIONS


class Refused(Exception):
    pass


class Provider(Protocol):
    def request(self, payload: dict, timeout: int) -> tuple[str, dict]: ...


class Fake:
    def request(self, payload, timeout):
        plan = fallback(choices(json.loads(payload["input"])))
        plan["financial"]["lens"] = "validate"
        return encode(plan), {}


class OpenAI:
    def request(self, payload, timeout):
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            raise ConnectionError
        conn = HTTPSConnection("api.openai.com", timeout=timeout)
        try:
            conn.request(
                "POST",
                "/v1/responses",
                encode(payload).encode(),
                {"Authorization": "Bearer " + key, "Content-Type": "application/json"},
            )
            response = conn.getresponse()
            if response.status != 200:
                raise ConnectionError
            body = response.read(131073)
            if len(body) > 131072:
                raise ValueError
            result = json.loads(body)
            if result.get("status") != "completed":
                raise Refused
            contents = [
                c for msg in result["output"] if msg["type"] == "message" for c in msg["content"]
            ]
            if len(contents) != 1 or contents[0]["type"] != "output_text":
                raise Refused
            return contents[0]["text"], result.get("usage") or {}
        finally:
            conn.close()


def interpret(data, config, adapter: Provider | None = None):
    if data["version"] != VERSIONS["projection"] or data["registry"] != VERSIONS["registry"]:
        raise ValueError("Unsupported projection")
    limits = config["limits"]
    provider = config["provider"]
    options = choices(data)
    payload = dict(
        model=config["model"],
        instructions=SYSTEM,
        input=encode(data),
        store=False,
        text={
            "format": dict(
                type="json_schema", name="interpretation", strict=True, schema=schema(options)
            )
        },
        max_output_tokens=limits["output"],
    )
    size = len(encode(payload))
    usage = dict(estimated_input_bytes=size, attempts=0, reported={})
    origin = "fallback"
    plan = fallback(options)
    if provider == "disabled" or (provider == "openai" and not config["external"]):
        reason = "disabled"
    elif len(payload["input"]) > limits["bytes"] or size > limits["input"]:
        reason = "input_limit"
    else:
        try:
            usage["attempts"] = 1
            raw, reported = (adapter or {"fake": Fake, "openai": OpenAI}[provider]()).request(
                payload, limits["timeout"]
            )
            usage["reported"] = {
                k: reported[k]
                for k in ("input_tokens", "output_tokens", "total_tokens")
                if type(reported.get(k)) is int and 0 <= reported[k] < 10**9
            }
            if usage["reported"].get("output_tokens", 0) > limits["output"]:
                raise ValueError
            plan = validate(raw, options, limits["response"])
            origin = provider
            reason = ""
        except TimeoutError:
            reason = "timeout"
        except Refused:
            reason = "refused"
        except (ValueError, KeyError, TypeError, RecursionError):
            reason = "invalid_output"
        except Exception:
            reason = "provider_unavailable"
    if reason:
        plan = validate(encode(plan), options, 12000)
    return dict(
        output=render(data, plan),
        origin=origin,
        reason=reason,
        usage=usage,
        plan=plan,
        validation="controlled_plan" if not reason else "deterministic_fallback",
    )
