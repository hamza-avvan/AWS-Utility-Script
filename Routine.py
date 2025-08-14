# routine.py
import time
from aws_utils import AWSUtils
from Helpers import Helpers

class Routine:
    def __init__(self, cf_utils, region):
        self.cf_utils = cf_utils
        self.region = region

    def create_configuration_after_domain_verification_ROUTINE(self, zone_id, zone_name, subdomain, profile):
        not_verify = True

        while not_verify:
            # Replace this with the task you want to execute
            print("Background task executed at:", time.strftime("%Y-%m-%d %H:%M:%S"))

            verification_status = AWSUtils.get_verification_status(zone_name, profile)
            print('[+] Verification Status: {}'.format(verification_status))

            if verification_status == 'Success':
                not_verify = False # VERIFIED

                list_conf_set = list_configuration_sets(profile)
                config_set_name = Helpers.get_config_set_name(zone_name)
                
                if config_set_name in list_conf_set:
                    print(f'[-] Configuration {config_set_name} already exists')
                    break

                redirector_domain = '{}.{}'.format(Helpers.generate_random_alphabet(), zone_name)   
                tracking_option = 'CustomRedirectDomain={}'.format(redirector_domain)
                AWSUtils.create_configuration_set(config_set_name, tracking_option, profile)
                print('[+] Created Configuration Set: {}'.format(config_set_name)) 

                AWSUtils.set_custom_mail_from_domain(zone_name, redirector_domain, profile)
                print('[+] Created Custom Mail From Domain: {}'.format(config_set_name)) 

                configuration_set = AWSUtils.get_configuration_set(config_set_name, profile)
                print('[+] Getting Configuration Set: {}'.format(configuration_set)) 

                dns_records = [
                    {"name": "tr", "content": "r.us-east-2.awstrack.me", "type": "CNAME", "proxied": True},
                    {"name": "_dmarc", "content": f"v=DMARC1; p=none;", "type": "TXT"},

                    # Update Custom Mail From Domain DNS Records.
                    # Ref: https://docs.aws.amazon.com/ses/latest/dg/mail-from.html 
                    {"name": redirector_domain, "content": f"feedback-smtp.{self.region}.amazonses.com", "type": "MX", "priority": 10},
                    {"name": redirector_domain, "content": '"v=spf1 include:amazonses.com ~all"', "type": "TXT"},
                ]
                
                if len(subdomain)>0:
                    dns_records.append({"name": f'_dmarc.{subdomain}', "content": "v=DMARC1; p=none;", "type": "TXT"})
                
                self.cf_utils.set_dns_records(zone_id, dns_records)
                print('[+] Added tr CNAME to remove tracking') 
                print('[+] Added Custom MAIL FROM Domain DNS record') 

                break
            
            # Delay for 1 minute
            time.sleep(60)
