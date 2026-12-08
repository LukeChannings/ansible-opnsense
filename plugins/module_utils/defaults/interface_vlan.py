from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_ONLY_MOD_ARG


INTERFACE_VLAN_MOD_ARGS = dict(
    device=dict(
        type='str', required=False, aliases=['vlanif'],
        description="Optional 'device' of the entry. Needs to start with 'vlan0'",
    ),
    interface=dict(
        type='str', required=False, aliases=['parent', 'port', 'int', 'if'],
        description='Existing VLAN capable interface - you must provide the network '
                    "port as shown in 'Interfaces - Assignments - Network port'"
    ),
    vlan=dict(
        type='int', required=False, aliases=['tag', 'id'],
        description='802.1Q VLAN tag (between 1 and 4094)'
    ),
    priority=dict(
        type='int', required=False, default=0, aliases=['prio', 'pcp'],
        description='802.1Q VLAN PCP (priority code point)'
    ),
    description=dict(type='str', required=True, aliases=['desc', 'name']),
    **STATE_ONLY_MOD_ARG,
)
