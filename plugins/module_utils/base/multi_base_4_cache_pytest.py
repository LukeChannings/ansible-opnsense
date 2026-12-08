import pytest

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_pytest import \
    pytest_mock_http_responses, MockAnsibleModuleWarnException, get_ansible_module_multi_params, \
    MockOPNsenseModule, AnsibleWarning, AnsibleError
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.util_pytest import log_test
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.base_testdata import GenericTestdata
from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.api import Session
from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.module import BaseModule


ENTRY_ARGS = dict(
    p1=dict(type='str', required=True),
    p2=dict(type='str'),
    link=dict(type='str'),
    state=dict(type='str'),
    enabled=dict(type='bool'),
    debug=dict(type='bool'),
    reload=dict(type='bool'),
    profiling=dict(type='bool'),
    match_fields=dict(type='list', elements='str'),
)
ENTRY_DEFAULTS = {
    'enabled': True, 'state': 'present', 'profiling': False, 'debug': False, 'reload': False,
    'p2': '', 'link': '',
}
LINKS = {
    'uuid-link-1': {'name': 'link1'},
    'uuid-link-2': {'name': 'link2'},
}


class LinkedTestdata(GenericTestdata):
    def __init__(self):
        super().__init__()
        self.gets = 0

    def _get(self) -> dict:
        self.gets += 1
        data = self.pack_data(self.state)
        data['test']['links'] = {'link': LINKS}
        return data


class MockLinkedModule(MockOPNsenseModule):
    FIELD_ID = 'p1'
    FIELDS_CHANGE = ['p2', 'link']
    FIELDS_ALL = ['p1', 'enabled', 'p2', 'link']
    FIELDS_TYPING = {'bool': ['enabled']}
    SEARCH_ADDITIONAL = {
        'existing_links': 'test.links.link',
    }

    def __init__(self, module: AnsibleModule, result: dict, session: Session = None, fail: dict = None,
                 multi: dict = None):
        MockOPNsenseModule.__init__(self, module=module, result=result, session=session, fail=fail, multi=multi)
        self.existing_links = {}

    def check(self) -> None:
        self._base_check()
        if self.p['state'] == 'present':
            self.find_single_link(field='link', existing=self.existing_links)


class MockCompositeModule(BaseModule):
    CMDS = MockOPNsenseModule.CMDS
    API_KEY_PATH = MockOPNsenseModule.API_KEY_PATH
    API_MOD = MockOPNsenseModule.API_MOD
    API_CONT = MockOPNsenseModule.API_CONT
    API_CONT_REL = MockOPNsenseModule.API_CONT_REL
    FIELDS_CHANGE = ['link']
    FIELDS_ALL = ['p1', 'p2', 'enabled', 'link']
    FIELDS_TYPING = {'bool': ['enabled']}
    EXIST_ATTR = 'existing'

    def __init__(self, module: AnsibleModule, result: dict, session: Session = None, fail: dict = None,
                 multi: dict = None):
        BaseModule.__init__(self=self, m=module, r=result, s=session, f=fail, multi=multi)
        self.existing = {}

    def check(self) -> None:
        self._base_check()


def _multi_module(entries: list, obj: BaseModule, params: dict = None, **kwargs):
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.multi import MultiModule

    am = MockAnsibleModuleWarnException()
    am.params = {
        **get_ansible_module_multi_params(),
        'reload': False,
        **(params if params is not None else {}),
    }
    am.params['multi'] = [{**ENTRY_DEFAULTS, **e} for e in entries]

    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}
    return MultiModule(
        module=am, result=result, entry_args=ENTRY_ARGS, kind='test', obj=obj, **kwargs,
    ), result


def test_build_multi_mod_args_keeps_inputs():
    log_test('multi-mod-args-inputs')

    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.multi import build_multi_mod_args
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import OPN_MOD_ARGS

    mod_args = dict(
        name=dict(type='str', required=True),
        match_fields=dict(type='list', elements='str', required=True),
    )
    args = build_multi_mod_args(mod_args=mod_args, not_required=['name'])

    assert not args['multi']['options']['name']['required']
    assert not args['multi']['options']['match_fields']['required']
    assert not args['multi']['options']['firewall']['required']
    assert mod_args['name']['required']
    assert mod_args['match_fields']['required']
    assert OPN_MOD_ARGS['firewall']['required']


def test_multi_caches_linked_entries(mocker):
    log_test('multi-cache-linked')

    testdata = LinkedTestdata()
    pytest_mock_http_responses(mocker=mocker, handler=testdata)

    mm, result = _multi_module(
        [
            {'p1': 'test1', 'link': 'link1'},
            {'p1': 'test2', 'link': 'link2'},
            {'p1': 'test3', 'link': 'link1'},
        ],
        obj=MockLinkedModule,
        params={'match_fields': ['p1']},
    )
    mm.process()

    assert testdata.gets == 1
    assert result['changed']
    assert sorted(e['link'] for e in testdata.state.values()) == ['uuid-link-1', 'uuid-link-1', 'uuid-link-2']


def test_multi_processes_entries_in_order(mocker):
    log_test('multi-order')

    testdata = LinkedTestdata()
    pytest_mock_http_responses(mocker=mocker, handler=testdata)

    names = [f'test{i}' for i in [3, 1, 2, 5, 4]]
    mm, _ = _multi_module(
        [{'p1': n, 'link': 'link1'} for n in names],
        obj=MockLinkedModule,
        params={'match_fields': ['p1']},
    )
    mm.process()

    assert [e['p1'] for e in testdata.state.values()] == names


def test_multi_diff_key_composite(mocker):
    log_test('multi-diff-key-composite')

    pytest_mock_http_responses(mocker=mocker, handler=GenericTestdata())

    mm, result = _multi_module(
        [
            {'p1': 'test1', 'p2': 'a'},
            {'p1': 'test1', 'p2': 'b'},
        ],
        obj=MockCompositeModule,
        params={'match_fields': ['p1', 'p2']},
    )
    mm.process()

    assert sorted(result['diff']['after']) == ['test1 | a', 'test1 | b']
    assert mm._entry_id({'p1': 'test2', 'p2': None}) == 'test2 | '


class MockKeyedModule(MockCompositeModule):
    MULTI_DIFF_KEY = ['p1', 'p2']


def test_multi_diff_key_from_class(mocker):
    log_test('multi-diff-key-class')

    testdata = GenericTestdata()
    pytest_mock_http_responses(mocker=mocker, handler=testdata)

    entries = [
        {'p1': 'test1', 'p2': 'a', 'link': 'x'},
        {'p1': 'test1', 'p2': 'b', 'link': 'y'},
    ]
    mm, result = _multi_module(entries, obj=MockKeyedModule)
    mm.process()

    assert mm.match_fields == ['p1', 'p2']
    assert sorted(result['diff']['after']) == ['test1 | a', 'test1 | b']

    entries[1]['link'] = 'z'
    mm, result = _multi_module(entries, obj=MockKeyedModule)
    mm.process()

    assert list(result['diff']['after']) == ['test1 | b']
    assert sorted(e['link'] for e in testdata.state.values()) == ['x', 'z']


@pytest.mark.parametrize('entry, mc, raises', [
    ({'p1': 'test1', 'p2': None}, {}, AnsibleWarning),
    ({'p1': 'test1', 'p2': None}, {'fail_verify': True}, AnsibleError),
    ({'p1': 'test1', 'p2': 'a'}, {'fail_verify': True}, None),
    ({'p1': 'test1', 'p2': None}, {'fail_verify': True, 'state': 'absent'}, None),
])
def test_multi_validate_required_if(mocker, entry, mc, raises):
    log_test('multi-required-if')

    pytest_mock_http_responses(mocker=mocker, handler=GenericTestdata())

    params = get_ansible_module_multi_params()
    params['multi_control'] = {**params['multi_control'], **mc}
    params['match_fields'] = ['p1']
    mm, _ = _multi_module(
        [entry],
        obj=MockCompositeModule,
        params=params,
        required_if=[('state', 'present', ('p2',))],
    )

    if raises is None:
        mm.process()

    else:
        with pytest.raises(raises):
            mm.process()
