
class Helpers:
    @staticmethod
    def get_config_set_name(domain):
        return domain.replace('.', '_')

    @staticmethod
    def generate_random_alphabet():
        length = random.randint(2, 3)
        return ''.join(random.choice(string.ascii_lowercase) for _ in range(length))

    @staticmethod
    def generate_dns_records(domain: str, dns_tokens, _type='CNAME'):
        dns_records = []

        for token in dns_tokens:
            if _type=='CNAME':
                name = f'{token}._domainkey.{domain}'
                value = f'{token}.dkim.amazonses.com'
                dns_record = {'name': name, 'content': value, 'type': _type}

            elif _type=='TXT':
                dns_record = {'name': '_amazonses', 'content': token, 'type': _type}

            dns_records.append(dns_record)
        return dns_records