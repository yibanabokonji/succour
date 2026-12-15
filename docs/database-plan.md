# Database plan

## Users
- id
- name
- phone number
- password (stored scrambled, never as plain text)
- home area
- location sharing consent (yes or no)
- emergency contact name (optional)
- emergency contact phone (optional)

## Alerts
- id
- user_id (linked to Users)
- type (Police, Medical, Fire or Domestic Violence)
- latitude and longitude (empty if the user did not share location)
- status (sent, cancelled, or stopped with "I'm safe")
- time created

## Trusted contacts
- id
- user_id (linked to Users)
- name
- phone number
- status (pending, accepted or declined)
- maximum 5 per user

## Notes
- Without location sharing, only police and trusted contacts are alerted, using the home area
