from ansible.module_utils.basic import AnsibleModule

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.api import \
    Session
from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.module import BaseModule
from ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.main import \
    to_digit, is_true


class Rule(BaseModule):
    FIELD_PK = 'sid'
    MULTI_DIFF_KEY = 'sid'
    CMDS = {
        'set': 'setRule',
        'search': 'searchinstalledrules',
        'toggle': 'toggleRule',
    }
    API_KEY_PATH = 'rules.rule'
    API_MOD = 'ids'
    API_CONT = 'settings'
    API_CONT_REL = 'service'
    API_CMD_REL = 'reloadRules'
    FIELDS_CHANGE = ['action']
    FIELDS_ALL = ['enabled']
    FIELDS_ALL.extend(FIELDS_CHANGE)
    FIELDS_TYPING = {
        'bool': ['enabled'],
        'select': ['action'],
        'int': ['sid'],
    }
    EXIST_ATTR = 'rule'
    QUERY_MAX_RULES = 5000

    def __init__(
            self, module: AnsibleModule, result: dict, multi: dict = None,
            session: Session = None, fail: dict = None,
    ):
        BaseModule.__init__(self=self, m=module, r=result, s=session, f=fail, multi=multi)
        self.rule = {}
        self.exists = False

    def check(self) -> None:
        if self.existing_entries is None:
            self.existing_entries = self.search_call()

        for rule in self.existing_entries:
            if rule[self.FIELD_PK] == self.p[self.FIELD_PK]:
                self.exists = True
                self.rule[self.FIELD_PK] = rule[self.FIELD_PK]
                self.rule['enabled'] = is_true(rule['enabled'])
                self.rule['action'] = rule['action']
                self.r['diff']['before'] = self.rule

        if not self.exists:
            self.m.fail_json(f"The provided rule '{self.p[self.FIELD_PK]}' was not found!")

        self.r['diff']['after'] = self.build_diff(data=self.p)
        self.r['changed'] = self.r['diff']['before'] != self.r['diff']['after']

    def process(self) -> None:
        if self.rule['action'] != self.p['action']:
            self.update()

        if self.rule['enabled'] != self.p['enabled']:
            self.toggle()

    def search_call(self) -> list:
        # NOTE: workaround for issue with incomplete response-data from 'get' endpoint:
        #   https://github.com/opnsense/core/issues/7094
        return self.s.post(cnf={
            **self.call_cnf,
            'command': self.CMDS['search'],
            'data': {'current': 1, 'rowCount': self.QUERY_MAX_RULES, 'sort': self.FIELD_PK},
        })['rows']

    def toggle(self) -> None:
        if not self.m.check_mode:
            self.s.post(cnf={
                **self.call_cnf, **{
                    'command': self.CMDS['toggle'],
                    'params': [self.p[self.FIELD_PK], to_digit(self.p['enabled'])],
                }
            })

    def update(self) -> None:
        if not self.m.check_mode:
            self.s.post(cnf={
                **self.call_cnf, **{
                    'command': self.CMDS['set'],
                    'params': [self.p[self.FIELD_PK]],
                    'data': {'action': self.p['action']}
                }
            })
