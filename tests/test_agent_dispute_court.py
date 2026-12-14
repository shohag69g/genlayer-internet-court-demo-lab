"""Local logic tests using a minimal genlayer stub.

These verify the deterministic contract logic (submission storage,
validation, verdict/score agreement) without GenLayer Studio.
Run: python3 -m pytest tests/ -q   (or plain python3 tests/test_agent_dispute_court.py)
"""
import importlib.util
import sys
import types
from pathlib import Path

# --- minimal genlayer stub -------------------------------------------------
genlayer = types.ModuleType("genlayer")


class _Address:
    def __init__(self, value="0x0000000000000000000000000000000000000001"):
        self.as_hex = value


class _UserError(Exception):
    pass


class _Return:
    def __init__(self, calldata):
        self.calldata = calldata


class _VM:
    UserError = _UserError
    Return = _Return

    @staticmethod
    def run_nondet_unsafe(leader_fn, validator_fn):
        result = leader_fn()
        assert validator_fn(_Return(result)), "validator rejected leader result"
        return result


class _Nondet:
    # Tests replace this with a fake judge.
    exec_prompt = staticmethod(lambda prompt, response_format=None: {})


class _Storage:
    @staticmethod
    def copy_to_memory(obj):
        return obj


class _Message:
    sender_address = _Address()


class _Public:
    @staticmethod
    def view(fn):
        return fn

    @staticmethod
    def write(fn):
        return fn


class _Contract:
    pass


class _GL:
    Contract = _Contract
    public = _Public
    vm = _VM
    nondet = _Nondet
    storage = _Storage
    message = _Message


genlayer.gl = _GL
genlayer.Address = _Address
genlayer.TreeMap = dict
genlayer.u32 = int
genlayer.allow_storage = lambda cls: cls
genlayer.__all__ = ["gl", "Address", "TreeMap", "u32", "allow_storage"]
sys.modules["genlayer"] = genlayer

spec = importlib.util.spec_from_file_location(
    "agent_dispute_court",
    Path(__file__).parent.parent / "contracts" / "agent_dispute_court.py",
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
AgentDisputeCourt = module.AgentDisputeCourt



def make_contract():
    c = AgentDisputeCourt.__new__(AgentDisputeCourt)
    c.cases = {}
    AgentDisputeCourt.__init__(c, "Internet Court Demo Lab")
    return c

DEAL="Buyer paid 50 USDC for a market research report delivered in 24 hours."
CLAIM="The report arrived three days late and half the sections were empty placeholders."
RESP="We delivered a complete report; the delay was caused by the buyer changing scope twice."

def test_open_respond_read():
    c=make_contract(); cid=c.open_case("0xseller",DEAL,CLAIM); assert cid==0
    assert c.get_case(0)["status"]=="open"
    c.respond(0,RESP); assert c.get_case(0)["status"]=="responded"
    assert c.get_court()["case_count"]==1

def test_rejects_short_texts():
    c=make_contract()
    for deal,claim in [("short",CLAIM),(DEAL,"short")]:
        try: c.open_case("0xseller",deal,claim)
        except _UserError: pass
        else: raise AssertionError("expected UserError")

def test_adjudicate_split_and_double_block():
    c=make_contract(); c.open_case("0xseller",DEAL,CLAIM); c.respond(0,RESP)
    _Nondet.exec_prompt=staticmethod(lambda prompt,response_format=None:{"winner":"buyer","buyer_refund_percent":50,"reason":"Late and partial, but scope changed."})
    r=c.adjudicate(0)
    assert r["winner"]=="split" and r["buyer_refund_percent"]==50  # percent wins over LLM label
    assert c.get_case(0)["status"]=="decided"
    try: c.adjudicate(0)
    except _UserError: pass
    else: raise AssertionError("expected double-adjudicate to fail")

def test_adjudicate_buyer_full_refund_no_response():
    c=make_contract(); c.open_case("0xseller",DEAL,CLAIM)
    _Nondet.exec_prompt=staticmethod(lambda prompt,response_format=None:{"winner":"split","buyer_refund_percent":100,"reason":"No delivery evidence and no response."})
    r=c.adjudicate(0); assert r["winner"]=="buyer"

if __name__=="__main__":
    test_open_respond_read(); test_rejects_short_texts()
    test_adjudicate_split_and_double_block(); test_adjudicate_buyer_full_refund_no_response()
    print("all tests passed")
