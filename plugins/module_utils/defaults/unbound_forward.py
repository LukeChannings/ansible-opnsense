from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_MOD_ARG


UNBOUND_FORWARD_MOD_ARGS = dict(
    domain=dict(
        type='str', required=False, aliases=['dom', 'd'],
        description='Domain of the host. All queries for this domain will be forwarded to the nameserver '
                    'specified. Leave empty to catch all queries and forward them to the nameserver'
    ),
    target=dict(
        type='str', required=True, aliases=['tgt', 'server', 'srv'],
        description='Server to forward the dns queries to'
    ),
    port=dict(
        type='int', required=False, default=53, aliases=['p'],
        description='DNS port of the target server'
    ),
    type=dict(type='str', required=False, choices=['forward'], default='forward'),
    forward_tcp=dict(
        type='bool', required=False, default=False, aliases=['forward_tcp_upstream', 'fwd_tcp'],
        description='Upstream queries use TCP only for transport regardless of global flag tcp-upstream. '
                    'Please note this setting applies to the domain, so when multiple forwarders are '
                    'defined for the same domain, all are assumed to use tcp only.'
    ),
    description=dict(type='str', required=False, aliases=['desc']),
    **STATE_MOD_ARG,
)
