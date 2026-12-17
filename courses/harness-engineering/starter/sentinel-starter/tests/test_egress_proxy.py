import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("egress_proxy", Path(__file__).resolve().parent.parent / "sandbox" / "egress_proxy.py")
ep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ep)
ALLOW = {"api.anthropic.com"}
PUBLIC = "160.79.104.10"          # any public address will do here


def fake(table):
    return lambda host, port: table[host]


def test_allowed_host_with_public_address():
    assert ep.decide("api.anthropic.com:443", ALLOW, fake({"api.anthropic.com": [PUBLIC]})) == (True, PUBLIC)


def test_case_and_trailing_dot_are_normalized():
    assert ep.decide("API.Anthropic.com.:443", ALLOW, fake({"api.anthropic.com": [PUBLIC]}))[0]


def test_host_not_on_list():
    ok, why = ep.decide("gist.github.com:443", ALLOW, fake({}))
    assert not ok and "allowlist" in why


def test_lookalike_host():
    assert not ep.decide("api.anthropic.com.evil.example:443", ALLOW, fake({}))[0]


def test_ip_literals_and_other_ports():
    assert not ep.decide(PUBLIC + ":443", ALLOW, fake({}))[0]
    assert not ep.decide("api.anthropic.com:80", ALLOW, fake({}))[0]


def test_rebinding_to_private_metadata_or_loopback_is_refused():
    for bad in (["10.0.0.5"], ["169.254.169.254"], ["127.0.0.1"], [PUBLIC, "192.168.1.9"], ["::1"]):
        ok, why = ep.decide("api.anthropic.com:443", ALLOW, fake({"api.anthropic.com": bad}))
        assert not ok and "non-public" in why, bad
