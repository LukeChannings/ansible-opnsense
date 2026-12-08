from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_MOD_ARG


HAPROXY_LUA_MOD_ARGS = dict(
    name=dict(
        type='str', required=True,
        description='Name to identify this Lua script'
    ),
    description=dict(
        type='str', required=False, default=None,
        description='Description for this Lua script'
    ),
    preload=dict(
        type='bool', required=False, default=True,
        description='Whether HAProxy should load and execute this Lua script on startup. '
        'Set to false when using require() function'
    ),
    filename_scheme=dict(
        type='str', required=False, default='id',
        choices=['id', 'name'],
        description='Specify the filename scheme for this Lua script. '
        'Usually using the ID is sufficient and most fail-safe. '
        'Use name when using require() function'
    ),
    content=dict(
        type='str', required=False, default=None,
        description='Paste the content of your Lua script here'
    ),
    **STATE_MOD_ARG,
)
