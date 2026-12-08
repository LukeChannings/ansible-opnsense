.. _modules_multi:

.. include:: ../_include/head.rst

===============
Mass Management
===============

**Tests**: `Functional <https://github.com/O-X-L/ansible-opnsense/blob/latest/tests/1_multi.yml>`_, `Unit <https://github.com/O-X-L/ansible-opnsense/tree/latest/plugins/module_utils/base>`_

This Ansible Collection has the ability to mass-manage many entries at once.

That can improve the processing speed as it can improve the amount of API calls needed.

This Multi-Handling needs to be supported by the module!

.. warning::

    Make sure to run a check-mode beforehand and manually verify the deletions!

    You can use the :code:`ansible.builtin.pause` module to wait for your review of the changes.

    We test the module behavior using `Unit-Tests <https://github.com/O-X-L/ansible-opnsense/actions/workflows/unit_test.yml>`_ AND `Functional-Tests <https://github.com/O-X-L/ansible-opnsense/tree/latest/tests>`_ - but there might be edge-case scenarios. This is especially true for newer OPNsense releases that had API-changes and were not fully tested yet.

----

Modules
*******

Each of these takes a list of entries with the arguments of its single module.
The existing entries, and the objects they link to by name, are fetched once per call instead of once per entry.
Entries are processed in the order they are listed, and the service is reloaded once at the end if anything changed and :code:`reload` is set.

..  csv-table:: Definition
    :header: "Module","Aliases for 'multi'","Single module"
    :widths: 30 30 40

    "alias_multi","aliases",":ref:`alias <modules_alias>`"
    "rule_multi","rules",":ref:`rule <modules_rule>`"
    "bind_record_multi","records",":ref:`bind_record <modules_bind>`"
    "bind_acl_multi","acls",":ref:`bind_acl <modules_bind>`"
    "interface_vlan_multi","vlans",":ref:`interface_vlan <modules_interface>`"
    "interface_vip_multi","vips",":ref:`interface_vip <modules_interface>`"
    "interface_bridge_multi","bridges",":ref:`interface_bridge <modules_interface>`"
    "gateway_multi","gateways",":ref:`gateway <modules_routing>`"
    "wireguard_server_multi","servers",":code:`wireguard_server`"
    "wireguard_peer_multi","peers, clients",":code:`wireguard_peer`"
    "nat_source_multi","rules",":ref:`nat_source <modules_nat_source>`"
    "nat_destination_multi","rules",":ref:`nat_destination <modules_nat_destination>`"
    "dnsmasq_host_multi","hosts",":ref:`dnsmasq_host <modules_dnsmasq>`"
    "dnsmasq_range_multi","ranges",":ref:`dnsmasq_range <modules_dnsmasq>`"
    "dnsmasq_option_multi","options",":ref:`dnsmasq_option <modules_dnsmasq>`"
    "unbound_dnsbl_multi","blocklists, dnsbls",":ref:`unbound_dnsbl <modules_unbound_dnsbl>`"
    "unbound_dot_multi","dots",":ref:`unbound_dot <modules_unbound_dot>`"
    "unbound_forward_multi","forwards",":ref:`unbound_forward <modules_unbound_forward>`"
    "haproxy_resolver_multi","resolvers",":ref:`haproxy_resolver <modules_haproxy>`"
    "haproxy_lua_multi","luas",":ref:`haproxy_lua <modules_haproxy>`"
    "haproxy_healthcheck_multi","healthchecks",":ref:`haproxy_healthcheck <modules_haproxy>`"
    "haproxy_server_multi","servers",":ref:`haproxy_server <modules_haproxy>`"
    "haproxy_backend_multi","backends",":ref:`haproxy_backend <modules_haproxy>`"
    "haproxy_acl_multi","acls",":ref:`haproxy_acl <modules_haproxy>`"
    "haproxy_action_multi","actions",":ref:`haproxy_action <modules_haproxy>`"
    "haproxy_frontend_multi","frontends",":ref:`haproxy_frontend <modules_haproxy>`"
    "acme_account_multi","accounts",":ref:`acme_account <modules_acmeclient>`"
    "acme_action_multi","actions",":ref:`acme_action <modules_acmeclient>`"
    "acme_validation_multi","validations",":ref:`acme_validation <modules_acmeclient>`"
    "acme_certificate_multi","certificates, certs",":ref:`acme_certificate <modules_acmeclient>`"
    "ids_rule_multi","rules",":ref:`ids_rule <modules_ids>`"
    "syslog_multi","destinations",":ref:`syslog <modules_syslog>`"
    "interface_assignment_multi","assignments",":code:`interface_assignment`"
    "frr_ospf3_interface_multi","interfaces",":code:`frr_ospf3_interface`"
    "tailscale_subnet_multi","subnets",":code:`tailscale_subnet`"
    "udpbroadcastrelay_multi","relays",":code:`udpbroadcastrelay`"

.. note::

    By default an entry that fails the argument verification is skipped with a warning.
    Set :code:`multi_control.fail_verify: true` to fail the module instead.

----

Module Arguments
****************

General
=======

..  csv-table:: Definition
    :header: "Parameter","Type","Required","Default","Aliases","Comment"
    :widths: 15 10 10 10 10 45

    "multi_control.fail_verify","boolean","false","false","multi_control.fail_verification","Fail module if a single entry fails the verification"
    "multi_control.fail_process","boolean","false","true","multi_control.fail_proc, multi_control.fail_processing","Fail module if a single entry fails to be processed"
    "multi_control.output_info","boolean","false","false","multi_control.info","Increase output verbosity"

Adding & Modifying
==================

..  csv-table:: Definition
    :header: "Parameter","Type","Required","Default","Aliases","Comment"
    :widths: 15 10 10 10 10 45

    "multi","list","false","\-","multi_control.many, + module-specific aliases","List of entries to manage (add/modify/delete)"
    "multi_control.state","absent/present","false","present","\-","IP-Address or DNS hostname of the target firewall. Must be included as 'common name' or 'subject alternative name' in the firewalls web-certificate to use 'ssl_verify=true'"
    "multi_control.override","dict","false","\-","multi_control.all, multi_control.overrides","Parameters to override for all entries"

Deleting Entries
=================

..  csv-table:: Definition
    :header: "Parameter","Type","Required","Default","Aliases","Comment"
    :widths: 15 10 10 10 10 45

    "multi_purge","list","false","\-","multi_control.multi_delete, multi_control.purge, multi_control.many_purge","The list of entries to purge (delete or disable)"
    "multi_control.purge_action","disable/delete","false","delete","\-","What action to perform on the entries matched by the purge"
    "multi_control.purge_filter","dict","false","\-","multi_control.purge_filters","Field-value pairs to filter on - per example: {param1: test} - to only purge items that have 'param1' set to 'test'"
    "multi_control.purge_filter_invert","boolean","false","false","\-","If true - it will purge all but the filtered ones"
    "multi_control.purge_filter_partial","boolean","false","false","\-","If true - the filter will also match if it is just a partial value-match"
    "multi_control.purge_unconfigured","boolean","false","false","multi_control.purge_orphaned, multi_control.purge_unknown","Usable if configured entries are supplied - will delete all entries NOT matched with the configured ones"
    "multi_control.purge_all","boolean","false","false","\-","If set to true and neither items, nor filters are provided - all items will be purged"

----

Examples
********

.. code-block:: yaml

    - hosts: firewalls
      connection: local
      gather_facts: false
      module_defaults:
        group/oxlorg.opnsense.all:
          firewall: 'opnsense.template.opnsense.oxl.app'
          api_credential_file: '/home/guy/.secret/opn.key'

        oxlorg.opnsense.rule_multi:
          match_fields: ['description']  # name == description

      tasks:
        - name: Adding & Updating multiple Aliases
          oxlorg.opnsense.alias_multi:
            aliases:
              - name: 'ANSIBLE_TEST_2_2'
                content: ['192.168.1.1', '192.168.1.3']

              - name: 'ANSIBLE_TEST_2_3'
                type: 'network'
                content: '192.168.10.0/24'

              - name: 'ANSIBLE_TEST_2_5'
                type: 'port'
                content: 81
                state: absent

              - name: 'ANSIBLE_TEST_2_7'
                type: 'url'
                content: 'http://test.template.opnsense.oxl.app'

              - name: 'ANSIBLE_TEST_2_8'
                type: 'urltable'
                content: 'https://www.spamhaus.org/drop/dropv6.txt'
                updatefreq_days: 2

              - name: 'ANSIBLE_TEST_2_9'
                type: 'geoip'
                content: 'DE'

              - name: 'ANSIBLE_TEST_2_11'
                type: 'dynipv6host'
                content:
                  - '::1000'
                  - '::f00d'
                interface: 'lan'

        - name: Removing all 'dynipv6host' aliases
          oxlorg.opnsense.alias_multi:
            multi_control:
              purge_filter:
                type: 'dynipv6host'

        - name: Adding & Updating multiple Aliases
          oxlorg.opnsense.rule_multi:
            rules:
              - name: 'ANSIBLE_TEST_2_1'
                source_net: '192.168.1.0/24'
                destination_invert: true
                destination_net: '10.1.0.0/8'
                action: 'block'

              - name: 'ANSIBLE_TEST_2_2'
                source_net: '192.168.0.0/24'
                destination_net: '192.168.10.0/24'
                destination_port: 8080
                protocol: 'TCP'
                interface: ['lan']

              - name: 'ANSIBLE_TEST_2_3'
                source_invert: true
                source_net: 'bogons'
                ip_protocol: 'inet6'
                action: 'block'

            multi_control:
              purge_unconfigured: true  # remove all existing entries not found in the provided entries (unconfigured/orphaned)


Troubleshooting
===============

To simplify troubleshooting of bad configuration there are some troubleshooting parameters available.

- info
- debug overall
- debug per rule

.. code-block:: yaml

    - name: Changing
      oxlorg.opnsense.rule_multi:
        rules: {...}

        multi_control:
          # if the module should fail if one entry has a bad config (default behaviour)
          fail_verify: true

          # if the module should fail if one entry fails to be processed
          fail_process: true

          # to output information of processed entries
          output_info: true

          # output verbose information about requests and processing
          debug: true
