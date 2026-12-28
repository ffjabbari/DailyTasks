"""US toll-free SMS registration for FFJ Consulting (work2), for when the LLC has an EIN.
  SMS_TAX_ID=<EIN> python3 scripts/sms-register.py            print the fields (EIN masked)
  SMS_TAX_ID=<EIN> python3 scripts/sms-register.py --submit   create, fill, attach the opt-in image, request a number, submit
The EIN comes from the environment, never a file. Never use an SSN: carriers verify against business records (Dec 2026 denial).
The opt-in image takes about a minute to process; if attaching it fails, wait and attach it, then request the number and submit."""
import os
import sys

import boto3

for k in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN"):
    os.environ.pop(k, None)

FIELDS = {
    "companyInfo.companyName": "FFJ Consulting LLC",
    "companyInfo.businessType": "PRIVATE_PROFIT",
    "companyInfo.taxId": os.environ.get("SMS_TAX_ID", ""),
    "companyInfo.taxIdAuthority": "EIN",
    "companyInfo.taxIdCountry": "US",
    "companyInfo.website": "https://ffjconsultingllc.com",
    "companyInfo.address1": "1039 Almont Ln",
    "companyInfo.city": "Webster Groves",
    "companyInfo.state": "MO",
    "companyInfo.zipCode": "63119",
    "companyInfo.isoCountryCode": "US",
    "contactInfo.firstName": "Fred",
    "contactInfo.lastName": "Jabbari",
    "contactInfo.supportEmail": "ffjabbari@gmail.com",
    "contactInfo.supportPhoneNumber": "+13143703779",
    "messagingUseCase.monthlyMessageVolume": "100",
    "messagingUseCase.useCaseCategory": "ACCOUNT_NOTIFICATIONS",
    "messagingUseCase.useCaseDetails": ("One status text each morning to FFJ Consulting staff (currently the owner only), summarizing the company's cloud costs "
                                        "and the results of scheduled system checks, with a link to a private status page that requires sign-in. "
                                        "Transactional account notifications only; no marketing or promotional content. About one message per day per recipient."),
    "messagingUseCase.privacyPolicyUrl": "https://ffjconsultingllc.com/privacy.html",
    "messagingUseCase.termsAndConditionsUrl": "https://ffjconsultingllc.com/sms-terms.html",
    "messagingUseCase.optInType": "DIGITAL_FORM",
    "messagingUseCase.optInDescription": ("Staff opt in on https://ffjconsultingllc.com/sms-opt-in.html by entering their mobile number and checking a box that "
                                          "states the program name, about one message per day, that message and data rates may apply, how to reply STOP "
                                          "and HELP, and links to the SMS terms and privacy policy. FFJ Consulting adds a number only after this agreement."),
    "messageSamples.messageSample1": ("FFJ Consulting Daily Status: 1 ok. Cloud costs this month $17.70, 42% of budget. Details: "
                                      "https://ffjconsultingllc.com/docs2/dailytasks/ Reply STOP to cancel, HELP for help."),
    "messageSamples.messageSample2": ("FFJ Consulting Daily Status: 1 check needs attention (cost report could not read one account). "
                                      "https://ffjconsultingllc.com/docs2/dailytasks/ Reply STOP to cancel."),
}
IMAGE = os.path.expanduser("~/REPO_CURSOR/FFJ-CONSULTING-LLC/infra/sms-registration/sms-opt-in.png")

def show():
    for k, v in FIELDS.items():
        if k == "companyInfo.taxId":
            v = ("*" * (len(v) - 4) + v[-4:]) if v else "(missing: set SMS_TAX_ID)"
        print(f"{k:42} {v}")
    print(f"{'messagingUseCase.optInImage':42} {IMAGE}")

def submit():
    assert FIELDS["companyInfo.taxId"], "set SMS_TAX_ID"
    c = boto3.Session(profile_name="website-deploy", region_name="us-east-1").client("pinpoint-sms-voice-v2")
    reg = c.create_registration(RegistrationType="US_TOLL_FREE_REGISTRATION",
                                Tags=[{"Key": "costaware:system", "Value": "dailytasks"}, {"Key": "costaware:component", "Value": "sms"}])
    rid = reg["RegistrationId"]
    print("registration", rid)
    for k, v in FIELDS.items():
        c.put_registration_field_value(RegistrationId=rid, FieldPath=k, **({"SelectChoices": [v]} if k in (
            "companyInfo.businessType", "companyInfo.taxIdAuthority", "messagingUseCase.monthlyMessageVolume",
            "messagingUseCase.useCaseCategory", "messagingUseCase.optInType") else {"TextValue": v}))
    att = c.create_registration_attachment(AttachmentBody=open(IMAGE, "rb").read(),
                                           Tags=[{"Key": "costaware:system", "Value": "dailytasks"}])
    c.put_registration_field_value(RegistrationId=rid, FieldPath="messagingUseCase.optInImage", RegistrationAttachmentId=att["RegistrationAttachmentId"])
    num = c.request_phone_number(IsoCountryCode="US", MessageType="TRANSACTIONAL", NumberCapabilities=["SMS"], NumberType="TOLL_FREE",
                                 RegistrationId=rid, DeletionProtectionEnabled=True,
                                 Tags=[{"Key": "costaware:system", "Value": "dailytasks"}, {"Key": "costaware:component", "Value": "sms"}])
    print("phone number", num["PhoneNumber"][-4:], num["Status"], num["PhoneNumberId"][-6:])
    v = c.submit_registration_version(RegistrationId=rid)
    print("submitted version", v["VersionNumber"], v["RegistrationVersionStatus"])

show() if "--submit" not in sys.argv else submit()
