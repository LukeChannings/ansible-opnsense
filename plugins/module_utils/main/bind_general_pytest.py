import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_pytest import \
    MockAnsibleModule, AnsibleError
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.bind_testdata import \
    pytest_mock_bind, SECRET, SECRET_DEFAULT

PARAMS = dict(
    ipv6=True, response_policy_zones=True, port=53530, listen_ipv4=['127.0.0.1'], listen_ipv6=['::1'],
    query_source_ipv4=None, query_source_ipv6=None, transfer_source_ipv4=None, transfer_source_ipv6=None,
    forwarders=[], filter_aaaa_v4=False, filter_aaaa_v6=False, filter_aaaa_acl=[], log_size=5, cache_size=50,
    recursion_acl=[], transfer_acl=[], query_acl=[], dnssec_validation='no', hide_hostname=False,
    hide_version=True, prefetch=True, ratelimit=False, ratelimit_count=None,
    ratelimit_except=['127.0.0.1', '::1'], rndc_algo=None, rndc_secret=None, enabled=True, reload=False,
)


def _run(params: dict, check_mode: bool = False) -> dict:
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import module_wrapper
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.bind_general import General

    module = MockAnsibleModule()
    module.params.update({**PARAMS, **params})
    module.check_mode = check_mode
    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}
    module_wrapper(General(module=module, result=result))
    assert SECRET not in str(result)
    assert SECRET_DEFAULT not in str(result)
    return result


def test_bind_general_rndc_key_is_set_and_idempotent(mocker):
    testdata = pytest_mock_bind(mocker)
    _run({})
    assert len(testdata.mutations()) == 1

    result = _run({'rndc_algo': 'hmac-sha512', 'rndc_secret': SECRET})
    assert result['changed']
    assert testdata.general['rndcalgo'] == 'hmac-sha512'
    assert testdata.general['rndcsecret'] == SECRET

    result = _run({'rndc_algo': 'hmac-sha512', 'rndc_secret': SECRET})
    assert not result['changed']
    assert len(testdata.mutations()) == 2


def test_bind_general_only_the_secret_differs(mocker):
    testdata = pytest_mock_bind(mocker)
    _run({})

    result = _run({'rndc_secret': SECRET})
    assert result['changed']
    assert testdata.general['rndcsecret'] == SECRET
    assert testdata.general['rndcalgo'] == 'hmac-sha256'


def test_bind_general_unset_rndc_key_is_kept(mocker):
    testdata = pytest_mock_bind(mocker)
    _run({'rndc_algo': 'hmac-sha384', 'rndc_secret': SECRET})

    # the plugin requires the secret - it must be sent back unchanged when other settings change
    result = _run({'log_size': 10})
    assert result['changed']
    assert testdata.calls[-1][1]['rndcsecret'] == SECRET
    assert testdata.general['rndcsecret'] == SECRET
    assert testdata.general['rndcalgo'] == 'hmac-sha384'

    result = _run({'log_size': 10})
    assert not result['changed']


def test_bind_general_check_mode(mocker):
    testdata = pytest_mock_bind(mocker)
    result = _run({'rndc_secret': SECRET}, check_mode=True)
    assert result['changed']
    assert len(testdata.mutations()) == 0


@pytest.mark.parametrize('secret', ['not base64', 'abc', 'c2VjcmV0!'])
def test_bind_general_rndc_secret_must_be_base64(mocker, secret: str):
    testdata = pytest_mock_bind(mocker)
    with pytest.raises(AnsibleError, match='not valid base64'):
        _run({'rndc_secret': secret}, check_mode=True)

    assert len(testdata.mutations()) == 0
