from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_MOD_ARG


UNBOUND_DOT_MOD_ARGS = dict(
    domain=dict(
        type='str', required=False, aliases=['dom', 'd'],
        description='Provide a domain to limit the DNS-over-TLS to or leave empty to act as a catch-all'
    ),
    target=dict(
        type='str', required=True, aliases=['tgt', 'server', 'srv'],
        description='Server to forward the dns queries to'
    ),
    port=dict(
        type='int', required=False, default=53, aliases=['p'],
        description='DNS port of the target server'
    ),
    verify=dict(
        type='str', required=False, aliases=['common_name', 'cn', 'hostname'],
        description='Verify if CN in certificate matches this value, if not set - '
                    'certificate verification will not be performed!'
    ),
    type=dict(type='str', required=False, choices=['dot'], default='dot'),
    **STATE_MOD_ARG,
)
