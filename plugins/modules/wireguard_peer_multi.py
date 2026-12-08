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
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.wireguard_peer import \
        WIREGUARD_PEER_MOD_ARGS
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.wireguard_peer import Peer

except MODULE_EXCEPTIONS:
    module_dependency_error()


# DOCUMENTATION = 'https://ansible-opnsense.oxl.app/modules/wireguard.html'
# EXAMPLES = 'https://ansible-opnsense.oxl.app/modules/wireguard.html'


class MultiCallbacks(MultiModuleCallbacks):
    @staticmethod
    def get_existing(meta_entry: Peer) -> dict:
        return {**MultiModuleCallbacks.get_existing(meta_entry), 'servers': None}

    @staticmethod
    def set_existing(entry: Peer, cache: dict):
        MultiModuleCallbacks.set_existing(entry, cache)
        entry.existing_servers = cache['servers']

    @staticmethod
    def update_existing(entry: Peer, cache: dict) -> dict:
        # the first entry linking servers looks them up; the rest reuse that lookup
        cache['servers'] = entry.existing_servers
        return MultiModuleCallbacks.update_existing(entry, cache)


def run_module():
    entry_multi_args = build_multi_mod_args(
        mod_args=WIREGUARD_PEER_MOD_ARGS,
        aliases=['peers', 'clients'],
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
        obj=Peer,
        kind='peer',
        entry_args=entry_multi_args,
        callbacks=MultiCallbacks(),
    )
    module.exit_json(**result)


def main():
    run_module()


if __name__ == '__main__':
    main()
