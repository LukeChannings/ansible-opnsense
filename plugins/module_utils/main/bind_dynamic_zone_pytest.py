import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_pytest import \
    MockAnsibleModule, AnsibleError, get_ansible_module_multi_params
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.bind_testdata import \
    pytest_mock_bind, Testdata_1_34

ZONE = 'dynamic.oxlorg'
REFUSED = 'accepts dynamic updates'
DOMAIN = dict(
    name=ZONE, mode='primary', primary=[], transfer_key_algo=None, transfer_key_name=None, transfer_key=None,
    allow_notify=[], transfer_acl=[], query_acl=[], ttl=86400, refresh=21600, retry=3600, expire=3542400,
    negative=3600, admin_mail='mail.opnsense.localdomain', server='opnsense.localdomain',
    allow_rndc_update=False, allow_dynamic_zone_change=False, state='present', enabled=True, reload=False,
)
RECORD = dict(
    domain=ZONE, name='@', type='NS', value='ns.oxlorg.', round_robin=False, allow_dynamic_zone_change=False,
    match_fields=['name', 'domain', 'type'], state='present', enabled=True, reload=False,
)


def _run(obj, params: dict, check_mode: bool = False) -> dict:
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import module_wrapper

    module = MockAnsibleModule()
    module.params.update(params)
    module.check_mode = check_mode
    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}
    module_wrapper(obj(module=module, result=result))
    return result


def _domain(params: dict = None, check_mode: bool = False) -> dict:
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.bind_domain import Domain
    return _run(Domain, {**DOMAIN, **(params or {})}, check_mode)


def _record(params: dict = None, check_mode: bool = False) -> dict:
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.bind_record import Record
    # every module-run is a process of its own
    Record.ZONES_WITHOUT_RECORDS.clear()
    return _run(Record, {**RECORD, **(params or {})}, check_mode)


def _record_multi(records: list) -> dict:
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.multi import \
        build_multi_mod_args, MultiModule
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.bind import BIND_REC_MOD_ARGS
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.bind_record import Record
    from ansible_collections.oxlorg.opnsense.plugins.modules.bind_record_multi import MultiCallbacks

    Record.ZONES_WITHOUT_RECORDS.clear()
    module = MockAnsibleModule()
    module.params = {
        **get_ansible_module_multi_params(), 'reload': False, 'match_fields': RECORD['match_fields'],
        # the argument-spec would supply the defaults of every entry
        'multi': [{**RECORD, **record} for record in records],
    }
    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}
    MultiModule(
        module=module, result=result, kind='record', obj=Record, callbacks=MultiCallbacks(),
        entry_args=build_multi_mod_args(mod_args=BIND_REC_MOD_ARGS)['multi']['options'],
    ).process()
    return result


def _dynamic_zone(mocker) -> Testdata_1_34:
    testdata = pytest_mock_bind(mocker)
    assert _domain({'allow_rndc_update': True})['changed']
    assert _record()['changed']
    return testdata


def test_bind_domain_is_static_unless_told_otherwise(mocker):
    testdata = pytest_mock_bind(mocker)
    _domain()
    # the plugin would enable it by default
    assert testdata.calls[-1][1]['allowrndcupdate'] == '0'

    _domain({'name': 'other.oxlorg', 'allow_rndc_update': True})
    assert testdata.calls[-1][1]['allowrndcupdate'] == '1'


def test_bind_domain_dynamic_is_idempotent(mocker):
    testdata = _dynamic_zone(mocker)
    mutations, serial = len(testdata.mutations()), testdata.serial(ZONE)

    assert not _domain({'allow_rndc_update': True})['changed']
    assert not _record()['changed']
    assert len(testdata.mutations()) == mutations
    assert testdata.serial(ZONE) == serial


@pytest.mark.parametrize('check_mode', [False, True])
@pytest.mark.parametrize('changed', [
    {'ttl': 3600},
    {'server': 'ns.oxlorg'},
    {'enabled': False},
    {'allow_rndc_update': False},
    {'state': 'absent'},
])
def test_bind_domain_dynamic_is_not_changed(mocker, changed: dict, check_mode: bool):
    testdata = _dynamic_zone(mocker)
    mutations, serial = len(testdata.mutations()), testdata.serial(ZONE)
    if 'state' in changed:
        # the module refuses to remove a domain that still has records anyway
        testdata.records.clear()

    with pytest.raises(AnsibleError, match=REFUSED):
        _domain({'allow_rndc_update': True, **changed}, check_mode=check_mode)

    assert len(testdata.mutations()) == mutations
    assert testdata.serial(ZONE) == serial


def test_bind_domain_dynamic_change_can_be_forced(mocker):
    testdata = _dynamic_zone(mocker)
    serial = testdata.serial(ZONE)

    result = _domain({'allow_rndc_update': True, 'ttl': 3600, 'allow_dynamic_zone_change': True})
    assert result['changed']
    assert testdata.serial(ZONE) != serial


def test_bind_domain_static_can_be_changed_and_made_dynamic(mocker):
    testdata = pytest_mock_bind(mocker)
    _domain()
    assert _domain({'ttl': 3600})['changed']
    assert _domain({'ttl': 3600, 'allow_rndc_update': True})['changed']
    assert testdata.calls[-1][1]['allowrndcupdate'] == '1'

    with pytest.raises(AnsibleError, match=REFUSED):
        _domain({'ttl': 7200, 'allow_rndc_update': True})


def test_bind_domain_made_by_the_plugin_default_is_dynamic(mocker):
    testdata = pytest_mock_bind(mocker)
    testdata.handle('domain', 'addPrimaryDomain', [], {'domain': {'domainname': ZONE}})

    with pytest.raises(AnsibleError, match=REFUSED):
        _domain()

    assert not _domain({'allow_rndc_update': True})['changed']


@pytest.mark.parametrize('check_mode', [False, True])
@pytest.mark.parametrize('changed', [
    {'value': 'other.oxlorg.'},
    {'name': 'www', 'type': 'A', 'value': '192.168.0.1'},
    {'enabled': False},
    {'state': 'absent'},
    {'value': 'second.oxlorg.', 'round_robin': True},
])
def test_bind_record_dynamic_is_not_changed(mocker, changed: dict, check_mode: bool):
    testdata = _dynamic_zone(mocker)
    mutations, serial = len(testdata.mutations()), testdata.serial(ZONE)

    with pytest.raises(AnsibleError, match=REFUSED):
        _record(changed, check_mode=check_mode)

    assert len(testdata.mutations()) == mutations
    assert testdata.serial(ZONE) == serial


def test_bind_record_dynamic_change_can_be_forced(mocker):
    testdata = _dynamic_zone(mocker)
    serial = testdata.serial(ZONE)

    result = _record({'value': 'other.oxlorg.', 'allow_dynamic_zone_change': True})
    assert result['changed']
    assert testdata.serial(ZONE) != serial


def test_bind_record_dynamic_empty_zone_takes_its_first_record_in_check_mode(mocker):
    testdata = pytest_mock_bind(mocker)
    _domain({'allow_rndc_update': True})
    mutations = len(testdata.mutations())

    assert _record(check_mode=True)['changed']
    assert len(testdata.mutations()) == mutations


def test_bind_record_multi_seeds_an_empty_dynamic_zone_once(mocker):
    testdata = pytest_mock_bind(mocker)
    _domain({'allow_rndc_update': True})
    records = [
        {'name': '@', 'type': 'NS', 'value': 'ns1.oxlorg.'},
        {'name': 'ns1', 'type': 'A', 'value': '192.168.0.1'},
    ]

    assert _record_multi(records)['changed']
    assert len(testdata.records) == 2
    mutations, serial = len(testdata.mutations()), testdata.serial(ZONE)

    assert not _record_multi(records)['changed']

    with pytest.raises(AnsibleError, match=REFUSED):
        _record_multi([*records, {'name': 'www', 'type': 'A', 'value': '192.168.0.2'}])

    assert len(testdata.mutations()) == mutations
    assert testdata.serial(ZONE) == serial


def test_bind_record_static_can_be_changed(mocker):
    pytest_mock_bind(mocker)
    _domain()
    assert _record()['changed']
    assert _record({'value': 'other.oxlorg.'})['changed']
    assert _record({'name': 'www', 'type': 'A', 'value': '192.168.0.1'})['changed']
    assert _record({'state': 'absent'})['changed']


def test_bind_record_secondary_zone_is_not_protected(mocker):
    testdata = pytest_mock_bind(mocker)
    # the plugin stores the setting for every zone but only renders it for primary ones
    testdata.handle('domain', 'addSecondaryDomain', [], {'domain': {'domainname': ZONE, 'primaryip': '192.168.0.1'}})
    assert _record()['changed']
    assert _record({'value': 'other.oxlorg.'})['changed']
