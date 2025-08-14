import argparse, os
from dotenv import load_dotenv
from aws_utils import AWSUtils
from cloudflare_utils import CloudFlareUtils
from Routine import Routine
from Helpers import Helpers

load_dotenv() # Read values from .env file into environment variables

# Bootstrapping/Configuring AWS, Cloudflare
CLOUDFLARE_EMAIL = os.environ.get('CLOUDFLARE_EMAIL')

def main():
    parser = argparse.ArgumentParser(description="Create an Amazon SES identity")
    parser.add_argument('--domain', help="Domain to register", required=True)
    parser.add_argument('--profile', help="Profile to use")
    parser.add_argument('--vpnip', default='143.244.200.44', help="VPN IP to be used in 'Allow Vpn Only' rule. Default IP is: 143.244.200.44")
    parser.add_argument('--logfile', default='/phishing_log.txt', help="Phishing log file to be restricted in 'Block Log.txt' Cloudflare Rule. Default value is: /phishing_log.txt")
    parser.add_argument('--subd', help="Subdomain to update the DMARC record. For example, if subdomain is tr.example.com then type tr")

    args = parser.parse_args()

    domain = args.domain
    subd = args.subd if args.subd else ''
    vpn_ip = args.vpnip if args.vpnip else '143.244.200.44'
    log_file = args.logfile if args.logfile else '/phishing_log.txt'
    profile = args.profile if args.profile else ''
    profile = '--profile {}'.format(profile) if profile else '' # Dont get confused. It's used to pass to aws cli

    cf_utils = CloudFlareUtils(CLOUDFLARE_EMAIL)
    routine = Routine(cf_utils, os.environ["AWS_DEFAULT_REGION"])
    
    zone_name = domain
    zones = cf_utils.get_zone(zone_name)

    zone_id = exit('No zones found') if zones is None else zones[0]['id']
    
    # print(AWSUtils.aws_wrapper(f'aws ses delete-identity --identities {zone_name}'))
    # print(AWSUtils.aws_wrapper(f'aws ses get-identity-dkim-attributes --identities {zone_name}'))
    # print(AWSUtils.aws_wrapper(f'aws sts get-caller-identity'))
    # AWSUtils.delete_configuration_set(Helpers.get_config_set_name(domain))
    # print(AWSUtils.list_configuration_sets(profile))
    # exit()
    
    txt_token = AWSUtils.get_txt_token(domain, profile) # Token for adding TXT record
    dkim_tokens = AWSUtils.get_dkim_tokens(domain, profile) # Token for adding TXT record
    
    cname_records = Helpers.generate_dns_records(domain, dkim_tokens) # DKIM for setting CNAMEs
    txt_record = Helpers.generate_dns_records(domain, [txt_token], 'TXT')

    # Set CNAME to cloudflare
    dns_records = txt_record + cname_records
    
    print('[+] Update Dns Records Of Zone: {}'.format(zone_name))    
    cf_utils.set_dns_records(zone_id, dns_records)

    # Adding Cloudflare Firewall Rules
    print('[+] Adding Cloudflare WAF Rule')
    cf_utils.prepare_firewall_rule('Allow VPN ONly', f'(ip.src ne {vpn_ip})', paused=True)
    cf_utils.prepare_firewall_rule('Outside US', '(ip.src in $blacklist) or (ip.geoip.country ne "US")')
    cf_utils.prepare_firewall_rule('Outside US', '(http.user_agent eq "^AppEngine-Google;") or (http.user_agent contains "*curl*") or (http.user_agent contains "*wget*") or (http.user_agent contains "*CensysInspect*") or (http.user_agent contains "*NetcraftSurveyAgent*") or (http.user_agent contains "*python-requests*") or (http.user_agent contains "*zgrab*") or (http.user_agent contains "HTTP Banner Detection") or (http.user_agent contains "*gdnplus.com*") or (http.user_agent contains "*jndi*") or (http.user_agent contains "*Gather Analyze Provide*") or (http.user_agent contains "*NetSystemsResearch*") or (http.user_agent contains "*CensysInspect*") or (http.user_agent contains "*masscan-ng*")')
    cf_utils.prepare_firewall_rule('Block Google ASN', '(ip.geoip.asnum eq 15169)')
    cf_utils.prepare_firewall_rule('Block Log.txt', f'(http.request.uri.path eq "{log_file}" and ip.src ne {vpn_ip})')
    cf_utils.add_firewall_rules(zone_id)

    print('[+] Background Dameon Started')
    # background_thread = threading.Thread(target=cf_utils.create_configuration_after_domain_verification_ROUTINE, args=(zone_id, zone_name, subd, profile,))
    # background_thread.daemon = True
    # background_thread.start()
    routine.create_configuration_after_domain_verification_ROUTINE(zone_id, zone_name, subd, profile)

    print('[+] Get Dns Records Of Updated Zone: {}'.format(zone_name))    
    cf_utils.get_domain_dns_record(zone_id, zone_name) # testing dns record

if __name__ == "__main__":
    main()