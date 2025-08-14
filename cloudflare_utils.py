# cloudflare_utils.py
import CloudFlare
import traceback

class CloudFlareUtils:
    def __init__(self, email):
        self.firewall_rules_data = []
        self.cf = CloudFlare.CloudFlare(email=email)

    def set_dns_records(self, zone_id: str, dns_records):
        try:
            for dns_record in dns_records:
                self.cf.zones.dns_records.post(zone_id, data=dns_record)
        except CloudFlare.exceptions.CloudFlareAPIError as e:
            print(e)
            print(f'/zones.dns_records.post {e} - API call failed')
        except Exception as e:
            print(e)
            print(f'/zones.dns_records.post - {e} - API call failed')

    def get_zone(self, domain: str):
        try:
            zones = self.cf.zones.get(params={'name': domain, 'per_page': 1})

            return zones
        except CloudFlare.exceptions.CloudFlareAPIError as e:
            print(f'/zones.dns_records.post {e} - API call failed')
        except Exception as e:
            print(f'/zones.dns_records.post - {e} - API call failed')

    def get_all_zones(self):
        zones = self.cf.zones.get()
        for zone in zones:
            zone_id = zone['id']
            zone_name = zone['name']
            print("zone_id=%s zone_name=%s" % (zone_id, zone_name))


    def prepare_firewall_rule(self, description, expression, action='block', paused=False):
        firewall_rule = {
            "filter": {
                "expression": expression,  # Modify this to your desired rule expression
                "paused": paused
            },
            "paused": paused,
            "action": action,
            "description": description
        }

        self.firewall_rules_data.append(firewall_rule)
        return self.firewall_rules_data
    
    
    """
        Make sure to call push_firewall_rule function before calling this function
        Note: Maximum 5 rules can be added to a zone
    """
    def add_firewall_rules(self, zone_id: str):
        firewall_rule_data = self.firewall_rules_data
        
        try:
            self.cf.zones.firewall.rules.post(zone_id, data=firewall_rule_data)
            print("[+] Firewall rule added successfully!")
        except Exception as e:
            print("Error:", e)

    def list_firewall_rules(self, zone_id: str):
        try:
            print(self.cf.zones.firewall.rules.get(zone_id))
        except Exception as e:
            print("Error:", e)

    def get_domain_dns_record(self, zone_id, zone_name):
        try:
            dns_records = self.cf.zones.dns_records.get(zone_id)
        except CloudFlare.exceptions.CloudFlareAPIError as e:
            print('/zones/dns_records.get %d %s - api call failed' % (e, e))

        # print the results - first the zone name
        print("zone_id=%s zone_name=%s" % (zone_id, zone_name))

        # then all the DNS records for that zone
        for dns_record in dns_records:
            r_name, r_type, r_value, r_id = dns_record['name'], dns_record['type'], dns_record['content'], dns_record['id']
            
            print('\t', r_id, r_name, r_type, r_value)

