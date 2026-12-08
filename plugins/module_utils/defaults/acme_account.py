from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_MOD_ARG


ACME_ACCOUNT_MOD_ARGS = dict(
    name=dict(
        type='str', required=True,
        description='Name to identify this account.',
    ),
    description=dict(
        type='str', required=False, aliases=['desc'],
        description='Description for this account.',
    ),
    email=dict(
        type='str', required=False,
        description='E-mail address for this account.',
    ),
    ca=dict(
        type='str', required=False, default='letsencrypt',
        choices=[
            'buypass', 'buypass_test', 'google', 'google_test', 'letsencrypt', 'letsencrypt_test', 'sslcom',
            'zerossl', 'custom',
        ],
    ),
    custom_ca=dict(
        type='str', required=False,
        description='The HTTPS URL of the custom ACME CA that should be used for this account and all associated '
                    'certificates. For example: https://ca.internal/acme/directory'
    ),
    eab_kid=dict(
        type='str', required=False,
        description='An value provided by the CA when using ACME External Account Binding (EAB).',
    ),
    eab_hmac=dict(
        type='str', required=False,
        description='An value provided by the CA when using ACME External Account Binding (EAB).',
    ),
    register=dict(
        type='bool', required=False, default=False,
        description='Register the selected account with the configured ACME CA',
    ),
    **STATE_MOD_ARG,
)

ACME_ACCOUNT_REQUIRED_IF = [
    ('ca', 'custom', ('custom_ca',)),
]
