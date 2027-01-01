from mikroapi.models.ppp import PPPActiveSession

REAL_PAYLOAD = {
    '.id': '*1',
    'name': 'maksim',
    'service': 'pppoe',
    'caller-id': 'AA:BB:CC:DD:EE:FF',
    'address': '10.10.0.5',
    'uptime': '2h15m30s',
    'encoding': 'MPPE 128',
    'session-id': '0x80A00001',
}


def test_ppp_active_parses_real_payload():
    session = PPPActiveSession.model_validate(REAL_PAYLOAD)

    assert session.id == '*1'
    assert session.name == 'maksim'
    assert session.service == 'pppoe'
    assert session.caller_id == 'AA:BB:CC:DD:EE:FF'
    assert session.address == '10.10.0.5'
    assert session.uptime == '2h15m30s'
    assert session.encoding == 'MPPE 128'
    assert session.session_id == '0x80A00001'


def test_ppp_active_optional_fields_may_be_absent():
    """An L2TP/PPTP session has no caller MAC and REST may omit .id / encoding."""
    session = PPPActiveSession.model_validate(
        {'name': 'vpnuser', 'service': 'l2tp', 'address': '10.20.0.2', 'uptime': '5m'}
    )

    assert session.id is None
    assert session.caller_id is None
    assert session.encoding is None
    assert session.session_id is None
    assert session.name == 'vpnuser'


def test_ppp_active_accepts_python_field_names_and_aliases():
    session = PPPActiveSession(name='a', service='pppoe', uptime='1s', caller_id='1.2.3.4')

    assert session.caller_id == '1.2.3.4'
    assert session.model_dump(by_alias=True)['caller-id'] == '1.2.3.4'
