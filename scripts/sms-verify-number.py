#!/usr/bin/env python3
"""SMS sandbox check of the owner's number (work2), run after the toll-free registration is approved.
  python3 scripts/sms-verify-number.py          AWS texts a code to the number
  python3 scripts/sms-verify-number.py 123456   confirm the code
"""
import os
import sys

import boto3

for k in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN"):
    os.environ.pop(k, None)
c = boto3.Session(profile_name="website-deploy", region_name="us-east-1").client("pinpoint-sms-voice-v2")
NUM = "+13143703779"
found = [v for v in c.describe_verified_destination_numbers()["VerifiedDestinationNumbers"] if v["DestinationPhoneNumber"] == NUM]
vid = found[0]["VerifiedDestinationNumberId"] if found else c.create_verified_destination_number(
    DestinationPhoneNumber=NUM, Tags=[{"Key": "costaware:system", "Value": "dailytasks"}])["VerifiedDestinationNumberId"]
if len(sys.argv) > 1:
    r = c.verify_destination_number(VerifiedDestinationNumberId=vid, VerificationCode=sys.argv[1])
    print("number ending", NUM[-4:], r["Status"])
else:
    c.send_destination_number_verification_code(VerifiedDestinationNumberId=vid, VerificationChannel="TEXT", LanguageCode="EN_US")
    print("code sent to the number ending", NUM[-4:])
