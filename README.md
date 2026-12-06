# Dosary

A Home Assistant integration that adds a sidebar page to log **who took which medication and when**,
with phone reminders. Built for households: everyone logs from their own phone through the
Home Assistant app, and the whole family history lives on your Home Assistant server.

The interface is available in English and Portuguese.

## Features

- Log a dose in a couple of taps: person, medication, dose and time (defaults to now, editable).
- The dose is suggested from the last one logged for that person and medication, with the most recent doses one tap away, and can always be changed.
- A "Today" view with everything logged today and the reminders coming up in the next 24 hours.
- History grouped by day, with filters by person, medication, taken or not taken, period (today, yesterday, last 7 or 30 days, a chosen day) and text in the notes; edit or delete entries; export the filtered list to Excel (CSV).
- Five looks, chosen per device in **Settings > Look**, all on the same data:
  - **Timeline**: today as a timeline, the next dose on top with Give now / Skip this one, and a sheet to log a dose.
  - **Family**: a card per person; open someone to give one of their medications in one tap, with Undo.
  - **Step by step**: one question at a time in large type, on a dark screen for the middle of the night.
  - **Week**: the week as a pill organiser, one row per person and medication, for tablets and computers.
  - **Classic**: the original form.
  - **Automatic** (the default) uses Timeline on phones and Week on screens 1000 px wide or more.
- Responsive on phones, foldables, tablets and desktop, following the Home Assistant light or dark theme.
- "Last dose" hint for the selected person and medication.
- Optional safety checks per medication: minimum interval between doses and maximum per 24 hours.
- Rename a medication in Settings and the new name is used everywhere: past doses, reminders and alerts. Renaming it to a name already in use merges the two, after confirmation.
  The page asks for confirmation before logging a dose that breaks them.
- Optional "Remind me of the next doses" switch when logging: every X hours for N days (for example an antibiotic every 8 hours for 3 days). Alerts count from that dose and stop at the end of the period. Off by default, so one-off doses create no reminders.
- Every phone alert has two buttons: **Taken** logs the dose now, with the last dose used for that person and medication; **Skipped** records that the dose was not taken (for medicines taken only when needed, such as for a fever). Either way the alert is cleared and the next reminder still goes off on schedule.
- An optional note on each dose, for example a body temperature.
- Reminders per person and medication:
  - **At set times** (e.g. 08:00, 20:00): alerts at that time unless a dose was logged in the 2 hours before.
  - **Every X hours**: alerts X hours after the last logged dose. Logging a dose (taken or skipped) moves the next alert automatically; there is no need to add the reminder again. Editing the time of a dose moves the next alerts too, and a reminder created with that dose keeps its period (for example 3 days) from the new time.
  - **Skip next**: silences only the next alert of a reminder, and only on the phones of the account that pressed it; other accounts still get it and the following alerts go off as usual. It can be restored until then. Turning a reminder off applies to everyone.
  - If nothing is logged 30 minutes later, a second alert is sent. No further alerts after that.
- Notifications through the Home Assistant companion app. Alerts use their own "Dosary" notification category and sound. With "Ring like an alarm" on (the default), they are also heard with the phone on silent or vibrate: on Android the alert is read aloud at full alarm volume, on iPhone it is a critical alert.
- Every alert fires a `dosary_alert` event, so you can add your own automations (SMS, speakers, lights).

## Installation

### With HACS (recommended)

1. In HACS, open the menu (three dots) > **Custom repositories**.
2. Add `https://github.com/claudiocoliveira/dosary` with the type **Integration**.
3. Find **Dosary** in HACS and select **Download**.
4. Restart Home Assistant.
5. Go to **Settings > Devices & services > Add integration** and search for **Dosary**.

New versions then appear in **Settings > Updates**.

### Manually

1. Copy the `custom_components/dosary` folder to `/config/custom_components/dosary`.
2. Restart Home Assistant and add the integration as above.

The page appears in the sidebar as **Dosary**, including in the Home Assistant app on every phone.

## Language

In the page, open **Settings > Language**:

- **Automatic** follows the Home Assistant language of each user.
- **Deutsch**, **English**, **Español**, **Français**, **Italiano** or **Português** forces that language for everyone.

The chosen language is also used for the notifications.

Translations live in `www/i18n/`, one file per language (`de.json`, `en.json`, `es.json`, `fr.json`, `it.json`, `pt.json`). To add a language, copy `en.json`, translate the values (keep the `{placeholders}`), and add its code to `LANGUAGES` in `const.py`, `LANGUAGE_CHOICES` in `logic.py` and `LANGUAGES` in `www/dosary-panel.js`.
To add a language, copy `en.json` to a new file named after the language code
(e.g. `es.json`), translate the values and add the code to `LANGUAGES` in
`const.py` and `www/dosary-panel.js`.

## Data

| File | Content |
| --- | --- |
| `/config/dosary/doses.csv` | Logged doses (`;` separated, opens in Excel) |
| `/config/dosary/settings.json` | Language, people, medications, reminders and alert targets |

Both files are included in Home Assistant backups.
If you edit the CSV by hand, reload the integration afterwards
(**Settings > Devices & services > Dosary > Reload**), otherwise the next change from the page overwrites it.

CSV columns: `id`, `taken_at` (`YYYY-MM-DD HH:MM`, local time), `person`, `medication`, `dose_amount`, `dose_unit`, `status` (`taken` or `skipped`), `notes`, `logged_by`.

Dose is optional. Units: `mg`, `g`, `mcg`, `ml`, `drops`, `tablets`, `capsules`, `sachets`, `puffs`, `iu`.

## Alerts

In **Settings > Where to send alerts**, choose the phones that receive alerts.
With nothing selected, alerts appear only in Home Assistant notifications.

### Custom sound

- **Android:** alerts use their own notification channel, "Dosary".
  After the first alert (or the test button), open the phone's
  **Settings > Apps > Home Assistant > Notifications** and choose a sound for that channel.
- **iPhone:** in **Settings > Alert sound**, enter the sound file name (with extension),
  as listed in the Home Assistant app under **Settings > Companion App > Notifications > Sounds**.
  Alerts use the time-sensitive interruption level so they get through Focus modes.

### The `dosary_alert` event

| Field | Description |
| --- | --- |
| `person` | Who the reminder is for |
| `medication` | Medication name |
| `due` | Scheduled time (ISO 8601) |
| `kind` | `due` (it is time) or `overdue` (still not logged 30 minutes later) |
| `message` | Ready-to-send text, in the chosen language |
| `reminder_id` | Reminder identifier |

Example automation:

```yaml
triggers:
  - trigger: event
    event_type: dosary_alert
    event_data:
      kind: overdue
actions:
  - action: notify.sms
    data:
      message: "{{ trigger.event.data.message }}"
```

## HTTP API

All endpoints require a logged-in Home Assistant user.

| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/dosary/data` | Entries and settings |
| POST / DELETE | `/api/dosary/reminders/{id}/skip` | Skip the next alert of a reminder for the calling account: `{"at": "YYYY-MM-DD HH:MM"}` (DELETE restores it) |
| POST | `/api/dosary/medications/rename` | Rename a medication everywhere (settings, reminders, every dose): `{"from", "to", "merge"}`; `merge: true` joins it with an existing medication of that name |
| POST | `/api/dosary/entries` | Log a dose: `{"person", "medication", "taken_at", "dose_amount", "dose_unit", "notes", "status"}`, plus optional `"reminder": {"interval_h", "days"}` |
| PUT | `/api/dosary/entries/{id}` | Update a dose |
| DELETE | `/api/dosary/entries/{id}` | Delete a dose |
| PUT | `/api/dosary/settings` | Replace the settings |
| POST | `/api/dosary/test` | Send a test alert |

## Disclaimer

Dosary is a logging and reminder tool. It does not give medical advice.
Minimum intervals and daily maximums are whatever you enter; take them from the leaflet or your doctor.

## Requirements

Home Assistant 2026.3 or newer (for the integration icon). Older versions work without the icon.
