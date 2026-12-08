from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_MOD_ARG


WIREGUARD_PEER_MOD_ARGS = dict(
    name=dict(type='str', required=True),
    public_key=dict(type='str', required=False, aliases=['pubkey', 'pub']),
    psk=dict(type='str', required=False, no_log=True),
    allowed_ips=dict(
        type='list', elements='str', required=False, default=[],
        aliases=[
            'tunnel_ips', 'tunnel_ip', 'tunneladdress', 'tunnel_adresses',
            'addresses', 'address', 'tunnel_address', 'allowed',
        ]
    ),
    server=dict(
        type='str', required=False,
        aliases=['target', 'server_address', 'serveraddress', 'endpoint']
    ),
    port=dict(type='int', required=False),
    keepalive=dict(type='int', required=False),
    servers=dict(type='list', elements='str', required=False, default=[], aliases=['instances']),
    link_servers=dict(
        type='bool', default=False, required=False,
        description="Whether you want to link servers instance by the peer. "
                    "If that is the case - you should disable 'link_peers' on your server-entries. "
                    "Will always be true if you supply any servers"
    ),
    **STATE_MOD_ARG,
)
