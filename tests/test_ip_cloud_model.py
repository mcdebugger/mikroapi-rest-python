from mikroapi.models.ip import IPCloud

REAL_PAYLOAD = {
    'back-to-home-vpn': 'revoked-and-disabled',
    'ddns-enabled': 'yes',
    'ddns-update-interval': 'none',
    'dns-name': 'example.sn.mynetname.net',
    'public-address': '1.2.3.4',
    'public-address-ipv6': '2001:470::1',
    'status': 'updated',
    'update-time': 'true',
}


def test_ip_cloud_parses_real_payload():
    cloud = IPCloud.model_validate(REAL_PAYLOAD)

    assert cloud.public_address == '1.2.3.4'
    assert cloud.public_address_ipv6 == '2001:470::1'
    assert cloud.dns_name == 'example.sn.mynetname.net'
    assert cloud.status == 'updated'
    assert cloud.ddns_enabled == 'yes'
    assert cloud.ddns_update_interval == 'none'
    assert cloud.update_time is True
    assert cloud.back_to_home_vpn == 'revoked-and-disabled'
    assert cloud.warning is None


def test_ip_cloud_update_time_false_string():
    cloud = IPCloud.model_validate({**REAL_PAYLOAD, 'update-time': 'false'})

    assert cloud.update_time is False


def test_ip_cloud_before_first_cloud_reply():
    """Cloud never answered: addresses and name are absent."""
    data = {
        'ddns-enabled': 'auto',
        'ddns-update-interval': 'none',
        'update-time': 'yes',
        'back-to-home-vpn': 'revoked-and-disabled',
    }
    cloud = IPCloud.model_validate(data)

    assert cloud.public_address is None
    assert cloud.public_address_ipv6 is None
    assert cloud.dns_name is None
    assert cloud.status is None


def test_ip_cloud_ignores_vpn_fields_from_cli_reference():
    data = {
        **REAL_PAYLOAD,
        'warning': 'Router is behind a NAT. Remote connection might not work.',
        'vpn-dns-name': 'example.vpn.mynetname.net',
        'vpn-port': '12345',
    }
    cloud = IPCloud.model_validate(data)

    assert cloud.warning.startswith('Router is behind a NAT')
    assert 'vpn-dns-name' not in cloud.model_dump(by_alias=True)


def test_ip_cloud_accepts_python_field_names():
    cloud = IPCloud(
        ddns_enabled='yes',
        ddns_update_interval='1h',
        update_time=True,
        back_to_home_vpn='revoked-and-disabled',
        public_address='203.0.113.10',
    )

    assert cloud.public_address == '203.0.113.10'
    assert cloud.ddns_update_interval == '1h'


def test_ip_cloud_serialization():
    cloud = IPCloud.model_validate(REAL_PAYLOAD)

    dumped = cloud.model_dump()
    assert dumped['public_address'] == '1.2.3.4'
    assert dumped['update_time'] is True

    by_alias = cloud.model_dump(by_alias=True)
    assert by_alias['public-address'] == '1.2.3.4'
    assert by_alias['update-time'] is True
