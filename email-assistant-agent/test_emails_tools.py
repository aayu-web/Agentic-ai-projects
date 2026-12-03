
from emails_tools import (
    list_all_emails,
    list_unread_emails,
    search_emails,
    filter_emails,
    get_email,
    mark_email_as_read,
    mark_email_as_unread,
    send_email,
    delete_email
)

print("\n1. ALL EMAILS")
print(list_all_emails())

print("\n2. UNREAD EMAILS")
print(list_unread_emails())

print("\n3. SEARCH EMAILS")
print(search_emails("Interview"))

print("\n4. FILTER EMAILS")
print(filter_emails(sender="boss@email.com"))

print("\n5. GET EMAIL")
print(get_email(1))

print("\n6. MARK AS READ")
print(mark_email_as_read(1))

print("\n7. MARK AS UNREAD")
print(mark_email_as_unread(1))

print("\n8. SEND EMAIL")
result = send_email(
    sender="you@email.com",
    recipient="alice@work.com",
    subject="Test Email",
    body="This is a test email from our AI email assistant."
)
print(result)

print("\n9. DELETE EMAIL")
print(delete_email(result["email_id"]))

print("\nALL TESTS COMPLETED!")
