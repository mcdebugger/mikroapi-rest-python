from mikroapi.services.base import build_payload


def test_build_payload_kebab_cases_keys():
    assert build_payload({'ddns_enabled': 'yes'}) == {'ddns-enabled': 'yes'}


def test_build_payload_stringifies_bools_with_default_words():
    assert build_payload({'update_time': False, 'flag': True}) == {
        'update-time': 'false',
        'flag': 'true',
    }


def test_build_payload_accepts_custom_bool_words():
    assert build_payload({'check_certificate': True}, true='yes', false='no') == {
        'check-certificate': 'yes',
    }


def test_build_payload_leaves_non_bools_untouched():
    assert build_payload({'channel': 'stable', 'mode': 'https'}) == {
        'channel': 'stable',
        'mode': 'https',
    }
