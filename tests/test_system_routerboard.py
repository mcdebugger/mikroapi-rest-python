from mikroapi.models.system import SystemRouterBoard


BASE_PAYLOAD = {
    'board-name': 'RB4011iGS+',
    'current-firmware': '7.24.1',
    'firmware-type': 'ipq4000L',
    'model': 'RB4011iGS+',
    'routerboard': True,
    'serial-number': 'HEX123456',
    'upgrade-firmware': '7.25',
}


def test_routerboard_old_payload_factory_fields():
    """RouterOS < 7.24: factory-firmware / factory-software."""
    data = {
        **BASE_PAYLOAD,
        'factory-firmware': '7.10',
        'factory-software': '7.10.2',
    }
    board = SystemRouterBoard.model_validate(data)

    assert board.minimum_firmware == '7.10'
    assert board.factory_firmware == '7.10'
    assert board.minimum_version == '7.10.2'


def test_routerboard_new_payload_minimum_fields():
    """RouterOS >= 7.24: minimum-firmware / minimum-version."""
    data = {
        **BASE_PAYLOAD,
        'minimum-firmware': '7.24',
        'minimum-version': '7.24',
    }
    board = SystemRouterBoard.model_validate(data)

    assert board.minimum_firmware == '7.24'
    assert board.factory_firmware == '7.24'
    assert board.minimum_version == '7.24'


def test_routerboard_minimum_firmware_wins_when_both_present():
    """If both keys arrive, the 7.24+ canonical key takes precedence."""
    data = {
        **BASE_PAYLOAD,
        'minimum-firmware': '7.24',
        'factory-firmware': '7.10',
        'minimum-version': '7.24',
        'factory-software': '7.10.2',
    }
    board = SystemRouterBoard.model_validate(data)

    assert board.minimum_firmware == '7.24'
    assert board.minimum_version == '7.24'


def test_routerboard_legacy_payload_without_minimum_version():
    """Legacy hardware omits the minimum OS version field entirely."""
    data = {
        **BASE_PAYLOAD,
        'factory-firmware': '6.49',
    }
    board = SystemRouterBoard.model_validate(data)

    assert board.minimum_firmware == '6.49'
    assert board.minimum_version is None


def test_routerboard_new_payload_without_minimum_version():
    """Newer RouterOS may also omit minimum-version on legacy boards."""
    data = {
        **BASE_PAYLOAD,
        'minimum-firmware': '7.24',
    }
    board = SystemRouterBoard.model_validate(data)

    assert board.minimum_firmware == '7.24'
    assert board.minimum_version is None


def test_routerboard_accepts_python_field_names():
    """Constructing with python attribute names keeps working."""
    board = SystemRouterBoard(
        board_name='RB4011iGS+',
        current_firmware='7.24.1',
        minimum_firmware='7.24',
        firmware_type='ipq4000L',
        minimum_version='7.24',
        model='RB4011iGS+',
        routerboard=True,
        serial_number='HEX123456',
        upgrade_firmware='7.25',
    )

    assert board.minimum_firmware == '7.24'
    assert board.minimum_version == '7.24'


def test_routerboard_accepts_legacy_python_field_name():
    """Old code constructing models with factory_firmware= still validates."""
    board = SystemRouterBoard(
        board_name='RB4011iGS+',
        current_firmware='7.24.1',
        factory_firmware='7.24',
        firmware_type='ipq4000L',
        minimum_version='7.24',
        model='RB4011iGS+',
        routerboard=True,
        serial_number='HEX123456',
        upgrade_firmware='7.25',
    )

    assert board.minimum_firmware == '7.24'
    assert board.factory_firmware == '7.24'


def test_routerboard_serialization():
    """model_dump uses python field names, by_alias emits kebab-case API keys."""
    data = {
        **BASE_PAYLOAD,
        'minimum-firmware': '7.24',
        'minimum-version': '7.24',
    }
    board = SystemRouterBoard.model_validate(data)

    dumped = board.model_dump()
    assert dumped['minimum_firmware'] == '7.24'
    assert dumped['minimum_version'] == '7.24'
    assert 'factory_firmware' not in dumped

    dumped_by_alias = board.model_dump(by_alias=True)
    assert dumped_by_alias['minimum-firmware'] == '7.24'
    assert dumped_by_alias['minimum-version'] == '7.24'
