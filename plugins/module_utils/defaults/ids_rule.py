from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    EN_ONLY_MOD_ARG


IDS_RULE_MOD_ARGS = dict(
    sid=dict(
        type='int', required=True, aliases=['id'],
        description='Unique signature-ID of the rule you want to modify'
    ),
    action=dict(
        type='str', required=False, aliases=['a'], default='alert',
        choices=['alert', 'drop'],
        description='Set action to perform here, only used when in IPS mode',
    ),
    **EN_ONLY_MOD_ARG,
)
