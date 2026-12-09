from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.tailscale_auth import Auth


def test_tailscale_auth_targets_the_authentication_object():
    assert Auth.API_MOD == 'tailscale'
    assert Auth.API_CONT == 'authentication'
    assert Auth.API_KEY_PATH == 'authentication'
    assert Auth.API_KEY_PATH_REQ == Auth.API_KEY_PATH


def test_tailscale_auth_manages_only_the_login_server():
    assert Auth.FIELDS_CHANGE == ['login_server']
    assert Auth.FIELDS_ALL == Auth.FIELDS_CHANGE
    assert Auth.FIELDS_TRANSLATE == {'login_server': 'loginServer'}


def test_tailscale_auth_login_server_is_a_plain_string():
    # the base reads FIELDS_TYPING unconditionally, so it must exist even empty
    assert Auth.FIELDS_TYPING == {}


def test_tailscale_auth_never_writes_the_pre_auth_key():
    # OPNsense's set merges the posted fields, so leaving the key out of
    # FIELDS_ALL keeps the stored one untouched
    for field in ['pre_auth_key', 'preAuthKey']:
        assert field not in Auth.FIELDS_ALL
        assert field in Auth.FIELDS_SECRET


def test_tailscale_auth_reloads_via_the_service_controller():
    assert Auth.API_CONT_REL == 'service'
    assert Auth.API_CMD_REL == 'reconfigure'
