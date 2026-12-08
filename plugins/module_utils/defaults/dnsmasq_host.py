from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_ONLY_MOD_ARG


DNSMASQ_HOST_MOD_ARGS = dict(
    description=dict(
        type='str', required=True, aliases=['desc'],
        description='DHCP host description.',
    ),
    host=dict(
        type='str', required=False, aliases=['h'],
        description='Name of the host, without the domain part.',
    ),
    domain=dict(
        type='str', required=False, aliases=['d'],
        description='Domain of the host.',
    ),
    local=dict(
        type='bool', required=False, default=False,
        description='Set the domain as local.',
    ),
    ip=dict(
        type='list', elements='str', required=False, default=[],
        description='IP addresses of the host.',
    ),
    aliases=dict(
        type='list', elements='str', required=False, default=[],
        description='Adds additional static A, AAAA and PTR records for the given alternative names (FQDN).',
    ),
    cnames=dict(
        type='list', elements='str', required=False, default=[],
        description='Adds additional CNAME records for the given alternative names.',
    ),
    client_id=dict(
        type='str', required=False,
        description='DHCP boot server address.',
    ),
    hardware_addr=dict(
        type='list', elements='str', required=False, aliases=['mac'], default=[],
        description='Hardware address of the client.',
    ),
    lease_time=dict(
        type='int', required=False,
        description='Time the lease is valid.',
    ),
    ignore=dict(
        type='bool', required=False, default=False,
        description='Ignore any DHCP packets of this host.',
    ),
    set_tag=dict(
        type='str', required=False,
        description='Tag to set for matching requests.',
    ),
    comments=dict(
        type='str', required=False,
        description='A comment for your reference (not parsed).',
    ),
    **STATE_ONLY_MOD_ARG,
)
