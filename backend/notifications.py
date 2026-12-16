def send_sms(phone, message):
    # For now this only prints the message.
    # A real SMS service can be connected here later.
    print(f"SMS to {phone}: {message}")
    return True


def notify_trusted_contacts(contacts, alert_type, home_area):
    for contact in contacts:
        if contact.status == "declined":
            continue
        send_sms(
            contact.phone,
            f"{alert_type} alert from someone who trusts you, near {home_area}. Please check on them.",
        )


def notify_added_contact(name, phone, user_name):
    send_sms(
        phone,
        f"Hi {name}, {user_name} added you as a trusted contact on Succour. Reply NO to decline.",
    )
