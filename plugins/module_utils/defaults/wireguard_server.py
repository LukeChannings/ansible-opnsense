from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_MOD_ARG


WIREGUARD_SERVER_MOD_ARGS = dict(
    name=dict(type='str', required=True),
    public_key=dict(type='str', required=False, aliases=['pubkey', 'pub']),
    private_key=dict(type='str', required=False, no_log=True, aliases=['privkey', 'priv']),
    port=dict(type='int', required=False),
    mtu=dict(type='int', required=False, default=1420),
    dns_servers=dict(
        type='list', elements='str', required=False, default=[], aliases=['dns'],
    ),
    allowed_ips=dict(
        type='list', elements='str', required=False, default=[],
        aliases=[
            'tunnel_ips', 'tunnel_ip', 'tunneladdress', 'tunnel_adresses',
            'addresses', 'address', 'tunnel_address', 'allowed',
        ]
    ),
    disable_routes=dict(type='bool', default=False, required=False, aliases=['disableroutes']),
    gateway=dict(type='str', required=False, aliases=['gw']),
    vip=dict(
        type='str', required=False,
        aliases=['vip_depend', 'carp', 'carp_depend'],
        description='The Virtual-CARP-IP (CARP VHID) to depend on. '
                    'When this virtual address is not in master state, then the instance will be shutdown'
    ),
    peers=dict(type='list', elements='str', required=False, default=[], aliases=['clients']),
    link_peers=dict(
        type='bool', default=True, required=False,
        description="Whether you want to link peers by the server instance. "
                    "If that is the case - you should disable 'link_servers' on your peer-entries. "
                    "Will always be true if you supply any peers."
    ),
    **STATE_MOD_ARG,
)
