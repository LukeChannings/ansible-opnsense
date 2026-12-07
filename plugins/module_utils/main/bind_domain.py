from copy import deepcopy

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.api import \
    Session
from ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.translate import \
    get_selected
from ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.main import \
    is_true
from ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.validate import \
    is_ip, is_unset
from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.module import BaseModule

DYNAMIC_ZONE_HINT = (
    'Every change makes the plugin write the zone-file with a new serial. If the zone has a journal of '
    "dynamic updates, BIND then fails to load it ('journal out of sync with zone') and answers SERVFAIL "
    "for the whole zone. Either leave it unchanged or set 'allow_dynamic_zone_change' and remove the "
    "journal-file ('<zone>.db.jnl') before the service is restarted."
)


def zone_accepts_dynamic_updates(mode: (str, dict), allow_rndc_update: (str, int, bool)) -> bool:
    # the plugin only renders the update-policy for primary zones
    return get_selected(mode) == 'primary' and is_true(allow_rndc_update)


def process_would_change(instance: BaseModule, process) -> bool:
    """Runs the process-logic of a module in check-mode to find out if it would change anything."""
    check_mode, changed, diff = instance.m.check_mode, instance.r['changed'], deepcopy(instance.r['diff'])
    instance.m.check_mode = True
    instance.r['changed'] = False

    try:
        process()
        return instance.r['changed']

    finally:
        instance.m.check_mode = check_mode
        instance.r['changed'] = changed
        instance.r['diff'] = diff


class Domain(BaseModule):
    FIELD_ID = 'name'
    CMDS = {
        'add': 'addPrimaryDomain',
        'del': 'delDomain',
        'set': 'setDomain',
        'search': 'get',
        'toggle': 'toggleDomain',
    }
    API_KEY_PATH = 'domain.domains.domain'
    API_MOD = 'bind'
    API_CONT = 'domain'
    API_CONT_REL = 'service'
    FIELDS_CHANGE = [
        'mode', 'primary', 'transfer_key_algo', 'transfer_key_name', 'transfer_key',
        'allow_notify', 'transfer_acl', 'query_acl', 'ttl', 'refresh', 'retry',
        'expire', 'negative', 'admin_mail', 'server', 'allow_rndc_update',
        # 'serial',
    ]
    FIELDS_ALL = ['enabled', FIELD_ID]
    FIELDS_ALL.extend(FIELDS_CHANGE)
    FIELDS_TRANSLATE = {
        'name': 'domainname',
        'mode': 'type',
        'primary': 'primaryip',
        'transfer_key_algo': 'transferkeyalgo',
        'transfer_key_name': 'transferkeyname',
        'transfer_key': 'transferkey',
        'allow_notify': 'allownotifysecondary',
        'transfer_acl': 'allowtransfer',
        'query_acl': 'allowquery',
        'admin_mail': 'mailadmin',
        'server': 'dnsserver',
        'allow_rndc_update': 'allowrndcupdate',
    }
    # plugin versions before 1.30 have no rndc-update setting
    FIELDS_OPTIONAL = ['allow_rndc_update']
    FIELDS_TYPING = {
        'bool': ['enabled', 'allow_rndc_update'],
        'list': ['primary', 'allow_notify', 'transfer_acl', 'query_acl'],
        'select': ['mode', 'transfer_key_algo'],
    }
    INT_VALIDATIONS = {
        'ttl': {'min': 60, 'max': 86400},
        'refresh': {'min': 60, 'max': 86400},
        'retry': {'min': 60, 'max': 86400},
        'expire': {'min': 60, 'max': 10000000},
        'negative': {'min': 60, 'max': 86400},
    }
    EXIST_ATTR = 'domain'
    # FIELDS_DIFF_EXCLUDE = ['serial']

    def __init__(self, module: AnsibleModule, result: dict, session: Session = None, fail: dict = None):
        BaseModule.__init__(self=self, m=module, r=result, s=session, f=fail)
        self.domain = {}
        self.existing_acls = None
        self.existing_records = None
        self.acls_needed = False

    def check(self) -> None:
        if self.p['state'] == 'present':
            for field in ['allow_notify', 'primary']:
                for ip in self.p[field]:
                    if not is_ip(ip, ignore_empty=True):
                        self.m.fail_json(
                            f"It seems you provided an invalid IP address as '{field}': '{is_ip}'"
                        )

            if self.p['mode'] != 'primary':
                self.CMDS['add'] = 'addSecondaryDomain'

            if not is_unset(self.p['query_acl']) or not is_unset(self.p['transfer_acl']):
                self.acls_needed = True
                self._search_acls()

        self.find(match_fields=[self.FIELD_ID])

        if self.exists:
            if self.p['state'] != 'present':
                # checking if domain has any record left before removing it; plugin seems to lack validation
                self._search_records()

                if self.existing_records is not None and len(self.existing_records) > 0:
                    for record in self.existing_records.values():
                        if get_selected(record['domain']) == self.domain['uuid']:
                            self.m.fail_json(
                                f"Unable to remove domain '{self.domain['name']}' - it has at least "
                                f"one existing record: '{get_selected(record['type'])}: "
                                f"{record['name']}.{self.domain['name']}'"
                            )

        if self.p['state'] == 'present':
            if self.acls_needed:
                self.find_multiple_links(
                    field='query_acl',
                    existing=self.existing_acls,
                )
                self.find_multiple_links(
                    field='transfer_acl',
                    existing=self.existing_acls,
                )

        self._base_check()

    def process(self) -> None:
        if self.exists and not self.p['allow_dynamic_zone_change'] and zone_accepts_dynamic_updates(
                mode=self.domain['mode'], allow_rndc_update=self.domain.get('allow_rndc_update', False),
        ) and process_would_change(self, self._base_process):
            self.m.fail_json(
                f"The domain '{self.p['name']}' accepts dynamic updates and would be changed! "
                f"{DYNAMIC_ZONE_HINT}"
            )

        self._base_process()

    def _search_acls(self) -> None:
        self.existing_acls = self.s.get(cnf={
            **self.call_cnf, **{'command': self.CMDS['search'], 'controller': 'acl'}
        })['acl']['acls']['acl']

    def _search_records(self) -> None:
        # to check if domain is still in use
        self.existing_records = self.s.get(cnf={
            **self.call_cnf, **{'command': self.CMDS['search'], 'controller': 'record'}
        })['record']['records']['record']
