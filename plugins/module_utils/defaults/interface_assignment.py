from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_MOD_ARG


INTERFACE_ASSIGNMENT_MOD_ARGS = dict(
    identifier=dict(
        type='str', required=False, aliases=['id'],
        description='Technical identifier of the interface'
    ),
    lock=dict(
        type='bool', required=False, default=True,
        description='Prevent interface removal.'
    ),
    description=dict(
        type='str', required=False, aliases=['desc']
    ),
    device=dict(
        type='str', required=False, aliases=['if', 'dev'],
        description='Device name to connect this interface to.'
    ),
    **STATE_MOD_ARG,
)
