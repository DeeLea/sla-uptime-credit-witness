import sys, types, json

# Stub the GenLayer module so pure logic can be unit-tested in CI.
gl = types.ModuleType('genlayer')
class Contract: pass
gl.contract = types.SimpleNamespace(Contract=Contract)
gl.u32 = int
gl.message = types.SimpleNamespace(sender_address='0x1111111111111111111111111111111111111111')
def deco(fn): return fn
gl.public = types.SimpleNamespace(write=deco, view=deco)
sys.modules['genlayer'] = gl

from sla_uptime_credit_witness import parse_tiers, uptime_bps, credit_for, validate_exclusion, SlaUptimeCreditWitness

TIERS = '9990:0;;9900:1000;;9500:2500;;0:5000'

def test_tiers_sorted_and_validated():
    assert parse_tiers(TIERS)[0] == (9990, 0)
    for bad in ('9990:100;;9900:1000', '9990:0;;9990:1000', '9990:0'):
        try:
            parse_tiers(bad); assert False, bad
        except ValueError:
            pass

def test_uptime_and_credit_deterministic():
    tiers = parse_tiers(TIERS)
    assert uptime_bps(43200, 130) == 9969
    assert credit_for(9969, tiers) == 1000
    assert credit_for(9995, tiers) == 0
    assert credit_for(9400, tiers) == 5000
    try:
        uptime_bps(43200, 50000); assert False
    except ValueError:
        pass

def test_exclusion_validation():
    assert validate_exclusion('{"excluded": true, "evidence": "scheduled maintenance"}')['excluded'] is True
    for bad in ('{"excluded": "yes", "evidence": "x"}', '{"excluded": false, "evidence": ""}'):
        try:
            validate_exclusion(bad); assert False, bad
        except ValueError:
            pass

def test_lifecycle_quote_and_roles():
    c = SlaUptimeCreditWitness('Example Cloud', 'https://example.com/sla', '0x2222222222222222222222222222222222222222', TIERS, 43200)
    assert json.loads(c.quote_credit(130)) == {'downtime_minutes': 130, 'uptime_bps': 9969, 'credit_bps': 1000}
    c.file_claim(130, 'API returned 503 for 130 minutes')
    state = json.loads(c.get_state())
    assert state['status'] == 'CLAIM_FILED' and state['credit_bps'] == 1000
    gl.message.sender_address = '0x3333333333333333333333333333333333333333'
    try:
        c.file_claim(10, 'nope'); assert False
    except ValueError:
        pass
    gl.message.sender_address = '0x1111111111111111111111111111111111111111'
