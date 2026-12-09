from ansible.module_utils.basic import AnsibleModule

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.api import \
    Session
from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.module import GeneralModule


class Auth(GeneralModule):
    CMDS = {
        'set': 'set',
        'search': 'get',
    }
    API_KEY_PATH = 'authentication'
    API_KEY_PATH_REQ = API_KEY_PATH
    API_MOD = 'tailscale'
    API_CONT = 'authentication'
    API_CONT_REL = 'service'
    API_CMD_REL = 'reconfigure'
    FIELDS_CHANGE = ['login_server']
    FIELDS_ALL = FIELDS_CHANGE
    FIELDS_TRANSLATE = {
        'login_server': 'loginServer',
    }
    FIELDS_TYPING = {}
    # the pre-auth key shares the model; it must never reach the diff, the
    # result or the set-payload
    FIELDS_SECRET = ['preAuthKey', 'pre_auth_key']
    URL_SCHEMES = ('https://', 'http://')

    def __init__(self, module: AnsibleModule, result: dict, session: Session = None):
        GeneralModule.__init__(self=self, m=module, r=result, s=session)

    def check(self) -> None:
        if not self.p['login_server'].startswith(self.URL_SCHEMES):
            self.m.fail_json(
                f"Value '{self.p['login_server']}' is not a valid login-server! "
                "It has to be a URL starting with 'https://' or 'http://'"
            )

        self._base_check()

    def search_call(self) -> dict:
        simplified = self.simplify_existing(self.search())

        for field in self.FIELDS_SECRET:
            simplified.pop(field, None)

        return simplified
