from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_MOD_ARG


FRR_OSPF3_INTERFACE_MOD_ARGS = dict(
    interface=dict(type='str', required=True, aliases=['name', 'int']),
    area=dict(
        type='str', required=False,
        description='Area in wildcard mask style like 0.0.0.0 and no decimal 0'
    ),
    passive=dict(type='bool', required=False, default=False),
    cost=dict(type='int', required=False),
    cost_demoted=dict(type='int', required=False, default=65535),
    carp_depend_on=dict(
        type='str', required=False,
        description='The carp VHID to depend on, when this virtual address is not in '
                    'master state, the interface cost will be set to the demoted cost'
    ),
    hello_interval=dict(type='int', required=False, aliases=['hello']),
    dead_interval=dict(type='int', required=False, aliases=['dead']),
    retransmit_interval=dict(type='int', required=False, aliases=['retransmit']),
    transmit_delay=dict(type='int', required=False, aliases=['delay']),
    priority=dict(type='int', required=False, aliases=['prio']),
    network_type=dict(
        type='str', required=False, aliases=['nw_type'],
        choices=['broadcast', 'point-to-point'],
    ),
    match_fields=dict(
        type='list', required=False, elements='str',
        description='Fields that are used to match configured interface with the running config - '
                    "if any of those fields are changed, the module will think it's a new entry",
        choices=['interface', 'area', 'passive', 'carp_depend_on', 'network_type'],
        default=['interface', 'area'],
    ),
    **STATE_MOD_ARG,
)
