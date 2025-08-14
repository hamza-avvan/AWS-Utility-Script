# aws_utils.py
import subprocess
import json

class AWSUtils:
    @staticmethod
    def aws_wrapper(cmd):
        return subprocess.check_output(cmd, universal_newlines=True)

    @staticmethod
    def get_dkim_tokens(domain: str, profile: str):
        cmd = f'aws ses verify-domain-dkim --domain {domain} {profile}'
        dkim = AWSUtils.aws_wrapper(cmd)
        jdkim = json.loads(dkim)
        return jdkim.get('DkimTokens', [])

    @staticmethod
    def get_txt_token(domain, profile=''):
        cmd = f'aws ses verify-domain-identity --domain {domain} {profile}'
        dkim = AWSUtils.aws_wrapper(cmd)
        jdkim = json.loads(dkim)
        return jdkim.get('VerificationToken', '')

    @staticmethod
    def get_custom_mail_from_domain(identity, profile=''):
        cmd = f'aws ses get-identity-mail-from-domain-attributes --identities {identity} {profile}'
        dkim = AWSUtils.aws_wrapper(cmd)
        jdkim = json.loads(dkim)
        return jdkim

    @staticmethod
    def set_custom_mail_from_domain(identity, subdomain, profile=''):
        cmd = f'aws ses set-identity-mail-from-domain --identity {identity} --mail-from-domain {subdomain}  {profile}'
        dkim = AWSUtils.aws_wrapper(cmd)
        return dkim

    @staticmethod
    def get_verification_status(domain: str, profile: str):
        cmd = f'aws ses get-identity-verification-attributes --identities {domain} {profile}'
        res = AWSUtils.aws_wrapper(cmd)
        jres = json.loads(res)
        return jres['VerificationAttributes'][domain]['VerificationStatus']

    @staticmethod
    def get_configuration_set(name: str, profile: str):
        cmd = f'aws sesv2 get-configuration-set --configuration-set-name {name} {profile}'
        res = AWSUtils.aws_wrapper(cmd)
        jres = json.loads(res)
        return jres

    @staticmethod
    def get_configuration_set(name: str, profile: str):
        cmd = f'aws sesv2 get-configuration-set --configuration-set-name {name} {profile}'
        res = AWSUtils.aws_wrapper(cmd)
        jres = json.loads(res)
        return jres

    @staticmethod
    def whoami():
        res = AWSUtils.aws_wrapper('aws sts get-caller-identity')
        jres = json.loads(res)
        return jres

    @staticmethod
    def list_configuration_sets(profile: str):
        cmd = f'aws sesv2 list-configuration-sets {profile}'
        res = AWSUtils.aws_wrapper(cmd)
        jres = json.loads(res)
        return jres['ConfigurationSets']

    @staticmethod
    def create_configuration_set(domain: str, trackingOptions: str, profile: str):
        domain = Helpers.get_config_set_name(domain)
        cmd = f'aws sesv2 create-configuration-set --configuration-set-name {domain} --tracking-options {trackingOptions} {profile}'
        res = AWSUtils.aws_wrapper(cmd)
        return res

    @staticmethod
    def delete_configuration_set(name):
        AWSUtils.aws_wrapper(f'aws sesv2 delete-configuration-set --configuration-set-name {name}')


