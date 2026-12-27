from mikroapi.models.system import SystemPackageUpdate


PAYLOAD = {
    'channel': 'stable',
    'installed-version': '7.20.1',
    'status': 'New version is available',
    'latest-version': '7.20.2',
}


def test_update_model_full_payload():
    update = SystemPackageUpdate.model_validate(PAYLOAD)

    assert update.channel == 'stable'
    assert update.installed_version == '7.20.1'
    assert update.status == 'New version is available'
    assert update.latest_version == '7.20.2'


def test_update_model_without_optional_fields():
    """GET may return only channel + installed-version before any check."""
    update = SystemPackageUpdate.model_validate(
        {'channel': 'stable', 'installed-version': '7.20.1'}
    )

    assert update.status is None
    assert update.latest_version is None


def test_update_model_accepts_python_field_names():
    update = SystemPackageUpdate(
        channel='long-term',
        installed_version='7.18.2',
        status='System is already up to date',
        latest_version=None,
    )

    assert update.status == 'System is already up to date'


def test_update_model_serialization_uses_kebab_case():
    update = SystemPackageUpdate.model_validate(PAYLOAD)

    dumped = update.model_dump(by_alias=True)
    assert dumped['installed-version'] == '7.20.1'
    assert dumped['latest-version'] == '7.20.2'
