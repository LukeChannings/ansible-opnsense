from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_MOD_ARG


BIND_ACL_MOD_ARGS = dict(
    name=dict(type='str', required=True, aliases=['n']),
    networks=dict(
        type='list', elements='str', required=False, aliases=['nets'],
    ),
    **STATE_MOD_ARG,
)
