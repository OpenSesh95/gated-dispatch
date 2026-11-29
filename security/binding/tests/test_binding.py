"""Proofs for authenticated parameters (shortlist item 7)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "security" / "binding"))
from binding import BindingError, ToolRegistry


@pytest.fixture()
def reg():
    r = ToolRegistry()
    r.register("my_rows", {
        "limit": {"type": "int"},
        "owner_email": {"type": "string", "authenticated": True, "claim": "email"},
    })
    return r


def test_authenticated_params_are_absent_from_the_model_schema(reg):
    schema = reg.model_schema("my_rows")
    assert list(schema["parameters"]) == ["limit"]  # owner_email is not hidden — absent


def test_binding_row_scopes_to_the_caller(reg):
    seen = {}
    out = reg.invoke("my_rows", {"limit": 5}, {"email": "a@b.c"},
                     lambda tool, bound: seen.update(bound) or "rows")
    assert seen == {"limit": 5, "owner_email": "a@b.c"}  # the claim value reached the call
    assert "a@b.c" not in str(out["record"])             # and never the record


def test_model_cannot_set_an_authenticated_parameter(reg):
    with pytest.raises(BindingError):
        reg.invoke("my_rows", {"owner_email": "attacker@x"}, {"email": "a@b.c"},
                   lambda t, b: None)


def test_missing_claim_and_bad_types_refuse(reg):
    with pytest.raises(BindingError):
        reg.invoke("my_rows", {"limit": 5}, {}, lambda t, b: None)          # no email claim
    with pytest.raises(BindingError):
        reg.invoke("my_rows", {"limit": "five"}, {"email": "a@b.c"}, lambda t, b: None)
    with pytest.raises(BindingError):
        reg.invoke("my_rows", {"nope": 1}, {"email": "a@b.c"}, lambda t, b: None)


def test_shadowing_is_a_registration_error():
    r = ToolRegistry()
    # a model parameter named after the claim an authenticated
    # parameter binds from — the model could spoof the binding
    with pytest.raises(BindingError):
        r.register("bad", {
            "email": {"type": "string"},
            "owner_email": {"type": "string", "authenticated": True, "claim": "email"},
        })
    # an authenticated parameter that names no claim
    with pytest.raises(BindingError):
        r.register("bad3", {"x": {"type": "string", "authenticated": True}})
