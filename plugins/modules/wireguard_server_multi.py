#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright: (C) 2026, Luke Channings <contact@lukechannings.com>
# GNU General Public License v3.0+ (see https://www.gnu.org/licenses/gpl-3.0.txt)

# see: https://docs.opnsense.org/development/api/plugins/wireguard.html

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.handler import \
    module_dependency_error, MODULE_EXCEPTIONS

try:
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import \
        module_multi_wrapper
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.multi import \
        build_multi_mod_args, MultiModuleCallbacks
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
        OPN_MOD_ARGS, RELOAD_MOD_ARG
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.wireguard_server import \
        WIREGUARD_SERVER_MOD_ARGS
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.wireguard_server import Server

except MODULE_EXCEPTIONS:
    module_dependency_error()


# DOCUMENTATION = 'https://ansible-opnsense.oxl.app/modules/wireguard.html'
# EXAMPLES = 'https://ansible-opnsense.oxl.app/modules/wireguard.html'


class MultiCallbacks(MultiModuleCallbacks):
    @staticmethod
    def get_existing(meta_entry: Server) -> dict:
        return {
            **MultiModuleCallbacks.get_existing(meta_entry),
            'vips': meta_entry.existing_vips,
            'peers': None,
        }

    @staticmethod
    def set_existing(entry: Server, cache: dict):
        MultiModuleCallbacks.set_existing(entry, cache)
        entry.existing_vips = cache['vips']
        entry.existing_peers = cache['peers']

    @staticmethod
    def update_existing(entry: Server, cache: dict) -> dict:
        # the first entry linking peers looks them up; the rest reuse that lookup
        cache['peers'] = entry.existing_peers
        return MultiModuleCallbacks.update_existing(entry, cache)


def run_module():
    entry_multi_args = build_multi_mod_args(
        mod_args=WIREGUARD_SERVER_MOD_ARGS,
        aliases=['servers'],
    )

    module_args = dict(
        **entry_multi_args,
        **RELOAD_MOD_ARG,
        **OPN_MOD_ARGS,
    )

    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True,
        required_one_of=[
            ('multi', 'multi_purge', 'multi_control.purge_all'),
        ],
    )

    result = dict(
        changed=False,
        diff={
            'before': {},
            'after': {},
        }
    )

    module_multi_wrapper(
        module=module,
        result=result,
        obj=Server,
        kind='server',
        entry_args=entry_multi_args,
        callbacks=MultiCallbacks(),
    )
    module.exit_json(**result)


def main():
    run_module()


if __name__ == '__main__':
    main()
