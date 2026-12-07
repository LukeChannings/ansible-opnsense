from copy import deepcopy

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_http_pytest import \
    MockHttpClient, MockHttpResponse
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.base_testdata import \
    MockOPNsenseController

# used to verify that the rndc-secret never reaches the module-result
SECRET = 'cm5kYy1zZWNyZXQtbXVzdC1ub3QtZXNjYXBlISEhISE='
SECRET_DEFAULT = 'VxtIzJevSQXqnr7h2qerrcwjnZlMWSGGFBndKeNIDfw='
ALGOS = ['hmac-sha512', 'hmac-sha384', 'hmac-sha256', 'hmac-sha224', 'hmac-sha1', 'hmac-md5']


def _select(options: list, selected: str) -> dict:
    return {o: {'value': o, 'selected': int(o == selected)} for o in options}


def _list(values: (str, list)) -> (dict, list):
    if isinstance(values, str):
        values = [v for v in values.split(',') if v != '']

    if len(values) == 0:
        # PHP serializes an empty list like that
        return []

    return {v: {'value': v, 'selected': 1} for v in values}


class Testdata_1_34(MockOPNsenseController):
    """
    Emulates the os-bind plugin (see: OPNsense/Bind/Api/*Controller.php & OPNsense/Bind/*.xml)
    * all controllers share the 'get' command - so requests are routed by controller
    * a new domain accepts rndc-updates if the request does not say otherwise (model-default)
    * every change of a domain or one of its records sets a new serial (Domain::serializeToConfig & setDomainSerial)
    """
    GENERAL_LISTS = [
        'listenv4', 'listenv6', 'forwarders', 'filteraaaaacl', 'recursion', 'allowtransfer', 'allowquery',
        'ratelimitexcept',
    ]
    DOMAIN_LISTS = ['primaryip', 'forwardserver', 'allownotifysecondary', 'allowtransfer', 'allowquery']
    DOMAIN_DEFAULTS = {
        'enabled': '1', 'primaryip': '', 'forwardserver': '', 'transferkeyalgo': '', 'transferkeyname': '',
        'transferkey': '', 'allownotifysecondary': '', 'allowtransfer': '', 'allowrndctransfer': '',
        'allowquery': '', 'allowrndcupdate': '1', 'ttl': '86400', 'refresh': '21600', 'retry': '3600',
        'expire': '3542400', 'negative': '3600', 'mailadmin': 'mail.opnsense.localdomain',
        'dnsserver': 'opnsense.localdomain',
    }

    def __init__(self):
        super().__init__()
        self.general = {
            'enabled': '0', 'disablev6': '0', 'enablerpz': '1', 'listenv4': '0.0.0.0', 'listenv6': '::',
            'querysource': '', 'querysourcev6': '', 'transfersource': '', 'transfersourcev6': '', 'port': '53530',
            'forwarders': '', 'filteraaaav4': '0', 'filteraaaav6': '0', 'filteraaaaacl': '', 'logsize': '5',
            'general_log_level': 'info', 'maxcachesize': '80', 'recursion': '', 'allowtransfer': '',
            'allowquery': '', 'dnssecvalidation': 'no', 'hidehostname': '0', 'hideversion': '0',
            'disableprefetch': '0', 'enableratelimiting': '0', 'ratelimitcount': '',
            'ratelimitexcept': '0.0.0.0,::', 'rndcalgo': 'hmac-sha256', 'rndcsecret': SECRET_DEFAULT,
        }
        self.domains = {}
        self.records = {}
        self.calls = []
        self._serial = 2612072030

    def commands(self) -> dict:
        return {}

    def handle(self, controller: str, command: str, params: list, data: dict = None) -> dict:
        handler = getattr(self, f'_{controller}_{command}', None)
        if handler is None:
            return self.RES_ERROR

        return handler(params, data)

    def mutations(self) -> list:
        return [call for call in self.calls if call[0] != 'reconfigure']

    def serial(self, name: str) -> str:
        return [d['serial'] for d in self.domains.values() if d['domainname'] == name][0]

    def _new_serial(self) -> str:
        self._serial += 1
        return str(self._serial)

    @staticmethod
    def _str(data: dict) -> dict:
        return {k: str(v) for k, v in data.items()}

    # general
    def _general_get(self, params: list, data: dict) -> dict:
        del params, data
        general = deepcopy(self.general)
        for field in self.GENERAL_LISTS:
            general[field] = _list(general[field])

        general['dnssecvalidation'] = _select(['no', 'auto'], general['dnssecvalidation'])
        general['rndcalgo'] = _select(ALGOS, general['rndcalgo'])
        return {'general': general}

    def _general_set(self, params: list, data: dict) -> dict:
        del params
        data = self._str(data['general'])
        self.calls.append(('general_set', data))
        if data.get('rndcsecret', self.general['rndcsecret']) == '':
            return {'result': 'failed', 'validations': {'general.rndcsecret': 'A value is required.'}}

        self.general.update(data)
        return {'result': 'saved'}

    def _acl_get(self, params: list, data: dict) -> dict:
        del params, data
        return {'acl': {'acls': {'acl': []}}}

    def _service_reconfigure(self, params: list, data: dict) -> dict:
        del params, data
        self.calls.append(('reconfigure', None))
        return self.RES_SUCCESS

    # domains
    def _domain_get(self, params: list, data: dict) -> dict:
        del params, data
        domains = {}
        for uuid, entry in self.domains.items():
            domain = deepcopy(entry)
            for field in self.DOMAIN_LISTS:
                domain[field] = _list(domain[field])

            domain['type'] = _select(['primary', 'secondary', 'forward'], domain['type'])
            domain['transferkeyalgo'] = _select(ALGOS, domain['transferkeyalgo'])
            domains[uuid] = domain

        return {'domain': {'domains': {'domain': domains if len(domains) > 0 else []}}}

    def _domain_add(self, zone_type: str, data: dict) -> dict:
        data = self._str(data['domain'])
        self.calls.append(('domain_add', data))
        uuid = self._new_uuid()
        self.domains[uuid] = {**self.DOMAIN_DEFAULTS, **data, 'type': zone_type, 'serial': self._new_serial()}
        return {'result': 'saved', 'uuid': uuid}

    def _domain_addPrimaryDomain(self, params: list, data: dict) -> dict:
        del params
        return self._domain_add('primary', data)

    def _domain_addSecondaryDomain(self, params: list, data: dict) -> dict:
        del params
        return self._domain_add('secondary', data)

    def _domain_setDomain(self, params: list, data: dict) -> dict:
        data = self._str(data['domain'])
        self.calls.append(('domain_set', data))
        if params[0] not in self.domains:
            return {'result': 'failed'}

        domain = self.domains[params[0]]
        data.pop('type', None)
        if any(domain.get(field) != value for field, value in data.items()):
            domain.update(data)
            domain['serial'] = self._new_serial()

        return {'result': 'saved'}

    def _domain_delDomain(self, params: list, data: dict) -> dict:
        del data
        self.calls.append(('domain_del', params[0]))
        if params[0] not in self.domains:
            return {'result': 'not found'}

        self.domains.pop(params[0])
        return {'result': 'deleted'}

    def _domain_toggleDomain(self, params: list, data: dict) -> dict:
        del data
        self.calls.append(('domain_toggle', params[0]))
        domain = self.domains[params[0]]
        domain['enabled'] = '0' if domain['enabled'] == '1' else '1'
        domain['serial'] = self._new_serial()
        return {'result': 'Enabled' if domain['enabled'] == '1' else 'Disabled', 'changed': True}

    # records
    def _record_bump(self, uuid: str) -> None:
        self.domains[self.records[uuid]['domain']]['serial'] = self._new_serial()

    def _record_get(self, params: list, data: dict) -> dict:
        del params, data
        names = {uuid: domain['domainname'] for uuid, domain in self.domains.items()}
        records = {}
        for uuid, entry in self.records.items():
            records[uuid] = {
                **entry,
                'domain': {d: {'value': n, 'selected': int(d == entry['domain'])} for d, n in names.items()},
                'type': _select(['A', 'AAAA', 'CNAME', 'MX', 'NS', 'TXT'], entry['type']),
            }

        return {'record': {'records': {'record': records if len(records) > 0 else []}}}

    def _record_searchRecord(self, params: list, data: dict) -> dict:
        del params
        rows = []
        for uuid, entry in self.records.items():
            if data.get('domain') in [None, '', entry['domain']]:
                # the grid returns the raw value and adds its description if that differs
                rows.append({
                    'uuid': uuid, **entry, '%domain': self.domains[entry['domain']]['domainname'],
                })

        return {'rows': rows, 'rowCount': len(rows), 'total': len(rows), 'current': 1}

    def _record_addRecord(self, params: list, data: dict) -> dict:
        del params
        data = self._str(data['record'])
        self.calls.append(('record_add', data))
        if data['domain'] not in self.domains:
            return {'result': 'failed', 'validations': {'record.domain': 'Option not in list.'}}

        uuid = self._new_uuid()
        self.records[uuid] = {'enabled': '1', **data}
        self._record_bump(uuid)
        return {'result': 'saved', 'uuid': uuid}

    def _record_setRecord(self, params: list, data: dict) -> dict:
        data = self._str(data['record'])
        self.calls.append(('record_set', data))
        if params[0] not in self.records:
            return {'result': 'failed'}

        self.records[params[0]].update(data)
        self._record_bump(params[0])
        return {'result': 'saved'}

    def _record_delRecord(self, params: list, data: dict) -> dict:
        del data
        self.calls.append(('record_del', params[0]))
        if params[0] not in self.records:
            return {'result': 'not found'}

        self._record_bump(params[0])
        self.records.pop(params[0])
        return {'result': 'deleted'}

    def _record_toggleRecord(self, params: list, data: dict) -> dict:
        del data
        self.calls.append(('record_toggle', params[0]))
        record = self.records[params[0]]
        record['enabled'] = '0' if record['enabled'] == '1' else '1'
        self._record_bump(params[0])
        return {'result': 'Enabled' if record['enabled'] == '1' else 'Disabled', 'changed': True}


class MockBindHttpClient(MockHttpClient):
    def _process(self, method: str, url: str, data: dict = None) -> MockHttpResponse:
        del method
        parts = url.replace(self.base_url, '').split('/')
        return MockHttpResponse(self._mock_handler.handle(
            controller=parts[1], command=parts[2], params=parts[3:], data=data,
        ))


def pytest_mock_bind(mocker) -> Testdata_1_34:
    testdata = Testdata_1_34()
    mocker.patch('httpx.Client', autospec=True).return_value = MockBindHttpClient(mock_handler=testdata)
    return testdata
