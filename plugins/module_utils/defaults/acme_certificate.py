from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_MOD_ARG


ACME_CERTIFICATE_MOD_ARGS = dict(
    name=dict(
        type='str', required=False, aliases=['cn'],
        description='Common Name (CN) and first Alt Name (subjectAltName) for this certificate.',
    ),
    description=dict(
        type='str', required=True, aliases=['desc'],
        description='Description for this certificate.',
    ),
    alt_names=dict(
        type='list', required=False, elements='str', default=[], aliases=['subject_alt_name'],
        description='Configure additional names that should be part of the certificate, i.e. www.example.com or '
                    'mail.example.com. Use TAB key to complete typing a FQDN.',
    ),
    account=dict(type='str', required=False),
    validation=dict(type='str', required=False),
    auto_renewal=dict(
        type='bool', required=False, default=True,
        description='Enable automatic renewal for this certificate to prevent expiration. When disabled, the cron '
                    'job will ignore this certificate.',
    ),
    renew_interval=dict(
        type='int', required=False, default=60,
        description='Specifies the days to renew the cert. The max value is 5000 days.',
    ),
    key_length=dict(
        type='str', required=False, default='key_4096',
        choices=['key_2048', 'key_3072', 'key_4096', 'key_ec256', 'key_ec384'],
        description='Specify the domain key length: key_2048, key_3072, key_4096, key_ec256 or key_ec384.',
    ),
    ocsp=dict(
        type='bool', required=False, default=False,
        description='Generate and add OCSP Must Staple extension to the certificate.',
    ),
    restart_actions=dict(
        type='list', required=False, elements='str', default=[],
        description='Choose the automations that should be run after certificate creation and renewal.',
    ),
    aliasmode=dict(
        type='str', required=False, default='none',
        choices=['none', 'automatic', 'domain', 'challenge'],
        description='Configure DNS alias mode to validate the certificate.',
    ),
    domainalias=dict(
        type='str', required=False,
        description='When setting DNS alias mode to "Domain Alias", enter the domain name that should be used for '
                    'certificate validation. Please refer to the acme.sh documentation for further information. ',
    ),
    challengealias=dict(
        type='str', required=False,
        description='When setting DNS alias mode to "Challenge Alias", enter the domain name that should be used '
                    'for certificate validation. Please refer to the acme.sh documentation for further '
                    'information.',
    ),
    **STATE_MOD_ARG,
)

ACME_CERTIFICATE_REQUIRED_IF = [
    ('aliasmode', 'domain', ('domainalias',)),
    ('aliasmode', 'challenge', ('challengealias',)),
]
