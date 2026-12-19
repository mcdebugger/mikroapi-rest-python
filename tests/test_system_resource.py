from mikroapi.models.system import SystemResource


BASE_PAYLOAD = {
    'architecture-name': 'arm64',
    'board-name': 'hAP ax^2',
    'build-time': '2026-10-01 13:29:47',
    'cpu': 'ARM64',
    'cpu-count': '4',
    'cpu-frequency': '864',
    'cpu-load': '0',
    'free-hdd-space': '96337920',
    'free-memory': '711393280',
    'platform': 'MikroTik',
    'total-hdd-space': '134217728',
    'total-memory': '1073741824',
    'uptime': '2h31m3s',
    'version': '7.26beta1',
    'write-sect-since-reboot': '437',
    'write-sect-total': '263060',
}


def test_resource_old_payload_factory_software():
    """RouterOS < 7.24: factory-software."""
    data = {**BASE_PAYLOAD, 'factory-software': '7.0.9'}
    resource = SystemResource.model_validate(data)

    assert resource.minimum_version == '7.0.9'
    assert resource.factory_software == '7.0.9'


def test_resource_new_payload_minimum_version():
    """RouterOS >= 7.24: minimum-version."""
    data = {**BASE_PAYLOAD, 'minimum-version': '7.0.9'}
    resource = SystemResource.model_validate(data)

    assert resource.minimum_version == '7.0.9'
    assert resource.factory_software == '7.0.9'


def test_resource_payload_without_minimum_version():
    """Some platforms omit the minimum-version / factory-software key entirely."""
    resource = SystemResource.model_validate(BASE_PAYLOAD)

    assert resource.minimum_version is None
    assert resource.factory_software is None


def test_resource_minimum_version_wins_when_both_present():
    """If both keys arrive, the 7.24+ canonical key takes precedence."""
    data = {
        **BASE_PAYLOAD,
        'minimum-version': '7.24',
        'factory-software': '7.0.9',
    }
    resource = SystemResource.model_validate(data)

    assert resource.minimum_version == '7.24'


def test_resource_accepts_python_field_names():
    """Constructing with python attribute names keeps working."""
    resource = SystemResource(
        architecture_name='arm64',
        board_name='hAP ax^2',
        build_time='2026-10-01 13:29:47',
        cpu='ARM64',
        cpu_count=4,
        cpu_frequency=864,
        cpu_load=0,
        minimum_version='7.0.9',
        free_hdd_space=96337920,
        free_memory=711393280,
        platform='MikroTik',
        total_hdd_space=134217728,
        total_memory=1073741824,
        uptime='2h31m3s',
        version='7.26beta1',
        write_sect_since_reboot=437,
        write_sect_total=263060,
    )

    assert resource.minimum_version == '7.0.9'


def test_resource_accepts_legacy_python_field_name():
    """Old code constructing models with factory_software= still validates."""
    resource = SystemResource(
        architecture_name='arm64',
        board_name='hAP ax^2',
        build_time='2026-10-01 13:29:47',
        cpu='ARM64',
        cpu_count=4,
        cpu_frequency=864,
        cpu_load=0,
        factory_software='7.0.9',
        free_hdd_space=96337920,
        free_memory=711393280,
        platform='MikroTik',
        total_hdd_space=134217728,
        total_memory=1073741824,
        uptime='2h31m3s',
        version='7.26beta1',
        write_sect_since_reboot=437,
        write_sect_total=263060,
    )

    assert resource.minimum_version == '7.0.9'
    assert resource.factory_software == '7.0.9'


def test_resource_serialization():
    """model_dump uses python field names, by_alias emits kebab-case API keys."""
    data = {**BASE_PAYLOAD, 'minimum-version': '7.0.9'}
    resource = SystemResource.model_validate(data)

    dumped = resource.model_dump()
    assert dumped['minimum_version'] == '7.0.9'
    assert 'factory_software' not in dumped

    dumped_by_alias = resource.model_dump(by_alias=True)
    assert dumped_by_alias['minimum-version'] == '7.0.9'
