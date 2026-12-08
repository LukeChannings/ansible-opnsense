from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_ONLY_MOD_ARG


DNSMASQ_OPTION_MOD_ARGS = dict(
    description=dict(
        type='str', required=True, aliases=['desc'],
        description='DHCP option description.',
    ),
    type=dict(
        type='str', required=False, options=['set', 'match'], default='set',
        description='"Set" to send it to a client in a DHCP offer or '
                    '"Match" to dynamically tag clients that send it in the initial DHCP request.',
    ),
    option=dict(
        type='int', required=False,
        description='DHCPv4 option to offer to the client.',
    ),
    option6=dict(
        type='int', required=False,
        description='DHCPv6 option to offer to the client.',
    ),
    interface=dict(
        type='str', required=False, aliases=['int'],
        description='Interface this options is set for.',
    ),
    tag=dict(
        type='list', elements='str', required=False, default=[], aliases=['t'],
        description='DHCP option is only sent when all the tags do match.',
    ),
    set_tag=dict(
        type='str', required=False,
        description='Tag to set for matching requests.',
    ),
    value=dict(
        type='str', required=False,
        description='Value (or values) to send to the client. '
                    'When using "Match", leave empty to match on the option only.',
    ),
    force=dict(
        type='bool', required=False, default=False,
        description='Always send the option, also when the client does not ask for it.',
    ),
    **STATE_ONLY_MOD_ARG,
)

DNSMASQ_OPTION_REQUIRED_IF = [
    ('state', 'present', ('option', 'option6'), True),
]
