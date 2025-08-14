# AmazonSES

### Install Dependencies
```sh
pip install -r requirements.txt
```

OR

```sh
python -m pip install -r requirements.txt
```

### Setting Up Credentials
Replace **.env.example** file to **.env** and paste your amazon/cloudflare credentials
```
CLOUDFLARE_API_KEY='*****************************'
CLOUDFLARE_EMAIL='**************************'
AWS_ACCESS_KEY_ID='**************************'
AWS_SECRET_ACCESS_KEY='**************************'
AWS_DEFAULT_REGION='**************************'
```

### Basic Usage
```
usage: main.py [-h] --domain DOMAIN [--profile PROFILE] [--vpnip VPNIP]
               [--logfile LOGFILE] [--subd SUBD]

Create an Amazon SES identity

optional arguments:
  -h, --help         show this help message and exit
  --domain DOMAIN    Domain to register
  --profile PROFILE  Profile to use
  --vpnip VPNIP      VPN IP to be used in 'Allow Vpn Only' rule. Default IP
                     is: 143.244.200.44
  --logfile LOGFILE  Phishing log file to be restricted in 'Block Log.txt'
                     Cloudflare Rule. Default value is: /phishing_log.txt
  --subd SUBD        Subdomain to update the DMARC record. For example, if
                     subdomain is tr.example.com then type tr
```