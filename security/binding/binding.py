"""Authenticated parameters — mcp-toolbox §5b's mechanism
(teardown C), as the gate's binding layer (shortlist
item 7; the toolbox server itself is HELD).

Every tool parameter is typed and validated. Two classes:
- MODEL parameters: supplied by the model, validated
  against their declared types, bound by the engine —
  never string-interpolated by the model, so injection is
  structural, not a discipline.
- AUTHENTICATED parameters: injected from the caller's
  VERIFIED auth claims at dispatch time. They are not
  model-visible (the model's schema never lists them) and
  not model-settable (an invocation that tries refuses).

Registration refuses a definition where a model parameter
would shadow an authenticated one — the collision is a
definition error, caught before any call exists.

The invocation record names authenticated parameters by
NAME only; their values bind into the executed call and
are never logged.
"""
from __future__ import annotations

_TYPES = {"string": str, "int": int, "float": (int, float), "bool": bool,
          "array": list, "map": dict}


class BindingError(ValueError):
    pass


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, dict] = {}

    def register(self, name: str, params: dict[str, dict]) -> dict:
        """params: {param_name: {type, authenticated?, claim?}}"""
        model_params, auth_params = {}, {}
        for pname, spec in params.items():
            if spec.get("type") not in _TYPES:
                raise BindingError(f"{name}.{pname}: unknown type {spec.get('type')!r}")
            if spec.get("authenticated"):
                if not spec.get("claim"):
                    raise BindingError(
                        f"{name}.{pname}: an authenticated parameter names its claim")
                auth_params[pname] = spec
            else:
                model_params[pname] = spec
        shadowed = set(model_params) & set(auth_params)
        if shadowed:
            raise BindingError(
                f"{name}: model parameters shadow authenticated ones: {sorted(shadowed)}")
        # The subtler shadow: a model parameter named after an
        # authenticated parameter's CLAIM — the model supplies
        # "email" hoping it lands where the verified claim binds.
        claim_names = {spec["claim"] for spec in auth_params.values()}
        claim_shadow = set(model_params) & claim_names
        if claim_shadow:
            raise BindingError(
                f"{name}: model parameters named after authenticated claims: "
                f"{sorted(claim_shadow)} — a claim is bound by the registry, never by the model")
        tool = {"name": name, "model": model_params, "authenticated": auth_params}
        self._tools[name] = tool
        return tool

    def model_schema(self, name: str) -> dict:
        """What the model sees: its parameters only. The
        authenticated set is not listed — not hidden, absent."""
        tool = self._tools[name]
        return {"tool": name,
                "parameters": {p: s["type"] for p, s in tool["model"].items()}}

    def invoke(self, name: str, model_args: dict, claims: dict, executor) -> dict:
        """Validate, bind, execute. executor(tool_name, bound)
        runs the call; the return carries the result plus the
        invocation record (authenticated values never in it)."""
        tool = self._tools.get(name)
        if tool is None:
            raise BindingError(f"unknown tool {name!r}")
        for arg in model_args:
            if arg in tool["authenticated"]:
                raise BindingError(
                    f"{name}.{arg} is an authenticated parameter — it is not model-settable")
            if arg not in tool["model"]:
                raise BindingError(f"{name}.{arg}: not a parameter of this tool")
        bound = {}
        for pname, spec in tool["model"].items():
            if pname in model_args:
                value = model_args[pname]
                expected = _TYPES[spec["type"]]
                if not isinstance(value, expected) or (spec["type"] != "float" and isinstance(value, bool) and spec["type"] != "bool"):
                    raise BindingError(f"{name}.{pname}: expected {spec['type']}, got {value!r}")
                bound[pname] = value
        for pname, spec in tool["authenticated"].items():
            claim = spec["claim"]
            if claim not in claims:
                raise BindingError(
                    f"{name}.{pname}: the caller's verified claims carry no {claim!r} — refusing")
            bound[pname] = claims[claim]
        result = executor(name, bound)
        record = {"tool": name,
                  "model_args": sorted(model_args),
                  "authenticated_bound": sorted(tool["authenticated"])}
        return {"result": result, "record": record}
