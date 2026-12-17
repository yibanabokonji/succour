# Succour

A community emergency alert app that works hand in hand with emergency services and nearby neighbours, so help reaches you faster.

## How it works

1. Register and log in
2. Tap Police, Medical, Fire or Domestic Violence on the dashboard
3. People within 200 m are alerted, along with the relevant emergency service
4. Neighbours are told to stay safe and call for help, not to approach

## Safety by design

- Tap and 5-second countdown with a Cancel button to prevent false alarms
- Only the approximate distance is shared with neighbours
- Domestic violence alerts go only to police and trusted contacts, never to neighbours
## Try the mockup

[Open the Succour mockup](https://yibanabokonji.github.io/succour/Succour%20mockup.html)

## What works so far

- Register and log in
- Send an alert (Police, Medical, Fire or Domestic Violence)
- Find alerts within 200 m
- Add and remove trusted contacts
- Messages to contacts are printed for now, and a real SMS service can be connected later

## Project files

- `docs/` has the screen notes and the database plan
- `backend/models.py` has the database tables
- `backend/app.py` has register, login and send alert
- `backend/alerts.py` decides who gets each alert
- `backend/requirements.txt` lists the libraries needed

## Tech

Python, JavaScript, HTML/CSS, SQL

## Status

In development

## Author

Built by Konji Yibanabo
