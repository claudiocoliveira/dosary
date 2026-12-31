<p align="center">
  <img src="custom_components/dosary/brand/icon@2x.png" alt="Dosary icon" width="112">
</p>

<h1 align="center">Dosary</h1>

<p align="center">
  <b>Log who took which medication and when, right inside Home Assistant.</b><br>
  Reminders on every phone, one-tap logging, and the whole household's history on your own server.
</p>

<p align="center">
  <a href="https://github.com/claudiocoliveira/dosary/releases"><img alt="Release" src="https://img.shields.io/github/v/release/claudiocoliveira/dosary?style=for-the-badge&color=23705D"></a>
  <a href="https://hacs.xyz"><img alt="HACS Custom" src="https://img.shields.io/badge/HACS-Custom-41BDF5?style=for-the-badge&logo=homeassistantcommunitystore&logoColor=white"></a>
  <img alt="Home Assistant 2026.3+" src="https://img.shields.io/badge/Home%20Assistant-2026.3%2B-18BCF2?style=for-the-badge&logo=homeassistant&logoColor=white">
  <a href="LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/license-MIT-7A4E9E?style=for-the-badge"></a>
  <a href="https://github.com/claudiocoliveira/dosary/actions/workflows/validate.yml"><img alt="Validate" src="https://img.shields.io/github/actions/workflow/status/claudiocoliveira/dosary/validate.yml?style=for-the-badge&label=validate"></a>
</p>

<p align="center">
  🇬🇧 English · 🇵🇹 Português · 🇪🇸 Español · 🇫🇷 Français · 🇮🇹 Italiano · 🇩🇪 Deutsch
</p>

<p align="center">
  <img src="docs/images/timeline.png" alt="Timeline" width="23%">
  <img src="docs/images/by-person.png" alt="By person" width="23%">
  <img src="docs/images/step-by-step.png" alt="Step by step" width="23%">
  <img src="docs/images/log-sheet.png" alt="Log a dose" width="23%">
</p>

---

## ✨ Features

| | |
| --- | --- |
| 💊 **Log in two taps** | Person, medication, dose and time. The dose comes from the person's dosage or the last one, and the time defaults to now. |
| 🏷️ **Medications** | A color for each medication across the app and exports, notes, and a dosage per person. |
| ⏰ **Reminders** | At fixed times every day, every few days, on chosen weekdays or monthly, or every X hours from the last dose (for example an antibiotic every 8 hours for 3 days). |
| 📱 **Actionable alerts** | Every phone alert has **Taken** and **Not Taken** buttons that log the answer without opening the app. |
| 🔔 **Alarm mode** | Alerts are heard on silent or vibrate: read aloud on Android, critical alerts on iPhone. |
| 🖼️ **Photos** | Each person can have a photo, adjusted in a round crop, or use the photo of their Home Assistant profile. |
| 👨‍👩‍👧 **Built for families** | Everyone logs from their own phone, and each account can skip an alert just for itself. |
| 🔐 **Permissions** | Choose what each Home Assistant account can do: log doses, edit the history, manage medications, reminders or their own alerts. |
| 🛡️ **Safety checks** | Optional minimum interval and daily maximum per medication, with a warning before logging. |
| 📒 **History** | Filter by person, medication, status, period or notes, see the details of each entry, edit it and export to Excel or PDF. |
| 🎨 **Five layouts, four colors** | Timeline, By Person, Step by Step, Weekly and Classic, in the theme's color or in green, yellow, red or blue, chosen on each device. |
| 🌍 **Six languages** | English, Portuguese, Spanish, French, Italian and German. Each account chooses its own, and its notifications follow it. |
| 🏠 **Local and private** | No cloud and no database: two plain files in your Home Assistant folder, included in backups. |

## 🎨 Layouts

Choose one in **Settings › General › Appearance**. The choice is saved on each device, so a phone and a wall tablet can use different layouts.

| Layout | Best for |
| --- | --- |
| 🕒 **Timeline** | Phones. Today as a timeline, newest first, with the doses due now on top, each with **Log Now** and **Skip Alert**. |
| 👥 **By Person** | Families. A card per person; open someone to log one of their medications in one tap, with Undo. |
| 🌙 **Step by Step** | Night time. One question at a time in large type, on a dark screen. |
| 🗓️ **Weekly** | Tablets and computers. The week as a pill organiser, one row per person and medication, with up to three doses per row in each day, each dot in the color of its medication. |
| 📋 **Classic** | The original single form. |

**Automatic** (the default) uses Timeline on phones and Weekly on screens 1000 px wide or more. All layouts follow the Home Assistant light or dark theme.

<p align="center">
  <img src="docs/images/weekly.png" alt="Weekly layout on a tablet" width="88%">
</p>

### 🎨 Colors

Each layout has its own color. In **Settings › General › Appearance › Color** you can keep it (**Theme**) or choose **Green**, **Yellow**, **Red** or **Blue**. The color changes the buttons, the highlights and the logo, works with every layout and with the light and dark themes, and is saved on each device, like the layout.

<p align="center">
  <img src="docs/images/colors.png" alt="Timeline in green, yellow, red and blue" width="88%">
</p>

## 📦 Installation

### With HACS (recommended)

1. In HACS, open the menu (⋮) › **Custom repositories**.
2. Add `https://github.com/claudiocoliveira/dosary` with the type **Integration**.
3. Find **Dosary** in HACS and select **Download**.
4. Restart Home Assistant.
5. Go to **Settings › Devices & services › Add integration** and search for **Dosary**.

New versions then appear in **Settings › Updates**.

### Manually

1. Copy the `custom_components/dosary` folder to `/config/custom_components/dosary`.
2. Restart Home Assistant and add the integration as above.

The page appears in the sidebar as **Dosary**, including in the Home Assistant app on every phone.

## ⏰ Reminders and alerts

Reminders are created and edited in the **Reminders** tab. On a phone, the form opens from the **Create Reminder** button, so the existing reminders stay in view.

Choose which devices receive alerts in **Settings › General › Alert Destinations**. Each device is listed with its name in Home Assistant and the account it belongs to; to change a name, rename the device in **Settings › Devices & services** in Home Assistant.

<p align="center">
  <img src="docs/images/reminders.png" alt="New reminder repeating on Mondays and Thursdays" width="80%">
</p>

- **At fixed times** (for example 08:00, 20:00): the alert rings at that time and stops 2 hours later. A dose logged up to 2 hours before or after the time counts for it, and the next alert stays at the next fixed time. On a phone keyboard without a colon, type 7.30, 7h30 or 730 for 07:30, and 20 for 20:00.
- **Repeat**: fixed-time reminders can repeat **every day**, **an interval in days** (every 2, 3 or more days), on **days of the week** (optionally every 2 or more weeks), or **monthly**, on a day of the month (the last day when the month is shorter) or on the first, second, third, fourth or last weekday of the month, optionally every 2 or more months. These count from a start date, and the form shows the next alerts before saving.
- **Every X hours**: alerts X hours after the last logged dose and stops 1 hour later. Logging a dose, taken or not, moves the next alert automatically, and editing the time of a dose moves it too.
- **Remind Next Doses**: a switch when logging that creates an every-X-hours reminder for N days, counting from that dose; it ends at the last dose of that period. When the medication already has an active reminder for that person, the switch is replaced by a note: an every-X-hours reminder can still be changed on purpose with **Change Reminder**, and a fixed-time reminder is changed in the Reminders tab, so logging never adds a second reminder by mistake.
- **Second alert**: if nothing is logged 30 minutes later, one more alert is sent.
- **End**: optionally set an end date, and a time if you want. With a time, a dose due exactly at that time is the last one; with only a date, the reminder ends at the end of that day.
- **Edit**: change a reminder, or move only its next alert to another time. Fixed-time reminders then return to their usual times; every-X-hours reminders count from the moved alert until a dose is logged. **Restore Schedule** undoes the change.
- **Skip Next Alert**: silences only the next alert, and only on the phones of the account that pressed it. Turning a reminder off applies to everyone.
- **Late doses**: while an alert is still on and nothing was logged, the dose stays at the top of the page as **late**, with how long ago it was due, before the next ones. In today's list it shows until when the alert stays on; if the time passes with nothing logged, it shows as **not logged**.
- **Several doses at the same time**: the top card lists them all, each with its own buttons (three at a time, with **See More** for the rest). **Log Now** opens the form already filled in, so a note can be added before saving. A new dose always starts with an empty form, and a form left untouched for 5 minutes is cleared; an edit left untouched for 5 minutes is cancelled without saving.

### ⏱️ Alert timing

Admins can change these values in **Settings › General › Alert Timing**:

| Setting | Default | What it does |
|---|---|---|
| Fixed times: margin before and after | 2 hours | A dose logged this long before or after a fixed time counts for it, and the alert stops when the margin ends. |
| Regular intervals: alert stays on for | 1 hour | How long an every-X-hours alert stays on after it rings. |
| Regular intervals: tolerance | 0 minutes | A dose logged within this many minutes of the alert keeps the schedule. Outside it, the next alert counts from the dose. |
| Multi-day reminders: tolerance | 1 day | For reminders that repeat on an interval in days, on days of the week or monthly, a dose logged up to this many days before or after the planned day counts for it. The schedule stays tied to the start date. With 0, the fixed-times margin is used. |

For example, with an alert every 8 hours at 19:30 and a tolerance of 10 minutes, a dose at 19:36 keeps the next alert at 03:30. A dose at 19:50 moves it to 03:50. With 0, the next alert always counts from the exact time of the dose.

### 🔊 Sound

- **Android**: alerts use their own notification category, "Dosary". After the first alert (or the test button), open the phone's **Settings › Apps › Home Assistant › Notifications** and choose a sound for it.
- **iPhone**: in **Settings › General › Alert Sound**, enter the sound file name with its extension, as listed in the Home Assistant app under **Settings › Companion App › Notifications › Sounds**.
- **Alarm Mode** (on by default): on Android the alert is also read aloud at the maximum alarm volume; on iPhone alerts are critical alerts. On Samsung phones, add Home Assistant to the Do Not Disturb exceptions.

### ⚡ The `dosary_alert` event

Every alert fires an event you can use in your own automations (SMS, speakers, lights).

| Field | Description |
| --- | --- |
| `person` | Who the reminder is for |
| `medication` | Medication name |
| `due` | Scheduled time (ISO 8601) |
| `kind` | `due` (it is time) or `overdue` (still not logged 30 minutes later) |
| `message` | Ready-to-send text, in the Home Assistant language |
| `reminder_id` | Reminder identifier |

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

## 🔐 Users and permissions

In **Settings › Users**, an administrator chooses what each Home Assistant account can do in Dosary:

| Permission | Allows |
| --- | --- |
| **Administrator** | Everything, including users, people, alert timing and sound |
| **Log doses** | Log doses, and correct or delete the entries the account logged itself |
| **Edit history** | Correct or delete any entry |
| **Medications** | Add, rename, remove and set limits |
| **Reminders** | Create, change and delete reminders |
| **Own alerts** | Choose which of their own devices receive alerts and skip alerts just for themselves |

There must always be at least one administrator, so the last one cannot be removed. When upgrading, Home Assistant administrators become Dosary administrators and every other account keeps all the other permissions. Accounts added later start with **Log doses** and **Own alerts**. The rules are enforced by the server, not just hidden in the page. An account with no permissions at all sees no medication data, only a message asking an administrator for access.

## 👥 People

In **Settings › People**, select **Edit** on a person to:

- **Change the name**: it changes everywhere, including past doses and reminders. It saves when you leave the field. Using a name that already exists merges the two, after confirmation; only administrators can do this.
- **Change the photo**: choose an image, then drag and zoom it inside the circle. The photo is stored in Dosary and never changes the one in Home Assistant.
- **Link a Home Assistant profile**: the person then shows the photo of that Home Assistant user, unless a photo was chosen in Dosary. When you add a person with the same name as a Home Assistant user, Dosary offers to link them.

Only administrators add, remove, merge or link people. An account linked to a person can change that person's name and photo, but not remove it or merge it into another person.

## 📒 History

<p align="center">
  <img src="docs/images/history.png" alt="History with filters" width="88%">
</p>

- **List**: entries grouped by day, newest first, with the medication and dose, the person, the time since the previous dose of the same medication for the same person, and the note, each on their own line. A gap shorter than the medication's minimum interval is highlighted. On a computer it becomes a table with an **Interval** column, the filters on the left and the details on the right.
- **Filters**: by person, medication, taken or not taken, period and text in the notes. On a phone, the people stay on top and the other filters open from the **Filters** button, which shows how many are active.
- **Details**: tap an entry to see who took it, when, the dose, the time since the previous dose, the next dose (or, for the latest one, the next planned dose from its reminder or minimum interval), the note and who logged it, with **Edit** and **Delete** for accounts allowed to change it.
- **Not taken doses**: editing one and saving it with **Save as Taken** records it as taken, with the usual dose filled in.
- **Export**: choose **Excel (.xlsx)**, **CSV (.csv)** or **PDF**. All include only the filtered entries and the interval between doses. The Excel and PDF files have the Dosary logo, a title, when and from where they were exported, and the filters used; the Excel file has real dates and times, a frozen header and filters on every column. Files are made on the device.

## 💊 Medications

<p align="center">
  <img src="docs/images/medications.png" alt="Editing a medication with its color, notes and dosage" width="40%">
</p>

Medications are managed in **Settings › Medications**, with a search box once the list grows. When adding one, the same fields below can be filled in straight away.

- **Limits**: optional minimum interval between doses and daily maximum, with a warning before logging a dose that breaks them. Leave them empty for no limit.
- **Color**: chosen from 30 distinct colors that never repeat and stay clear of the colors used for late or not-taken doses. If you don't choose one, the most different free color is assigned. The color shows as a small square next to the name across the app, as a side bar in the history, on the weekly view dots, as a tinted cell in Excel and as a square in the PDF. When all colors are in use, the color of a medication with no doses in the last 90 days can be reused.
- **Notes**: for example "shake first". They show under the medication when logging, on the next-dose card and in the details of each dose.
- **Dosage**: the usual dose per person, chosen from the configured people (for example 9 drops for one and 12 for another). It fills in the dose when logging for that person, and can still be changed before saving.
- **Units**: mg, g, mcg, ml, drops, tablets, capsules, sachets, puffs, suppositories, patches, ampoules, sprays and IU, in each language, in the singular for a dose of one.
- **Rename**: the new name is used everywhere, including past doses and reminders. Renaming to a name already in use merges the two, after confirmation, keeping the notes and dosages.

## 🌍 Languages

**Settings › General › Language**: every account chooses its own language, and it applies on all of its devices. **Automatic** follows the language of the account's Home Assistant profile. Notifications on each phone use the language of the account that phone belongs to.

Texts that belong to no account, such as the Home Assistant notification shown when no destination is chosen, the `message` of the `dosary_alert` event (for example, for SMS) and error messages, use the Home Assistant language.

Translations live in `custom_components/dosary/www/i18n/`, one file per language. To add one, copy `en.json`, translate the values (keep the `{placeholders}`) and add its code to `LANGUAGES` in `const.py`, `LANGUAGE_CHOICES` in `logic.py` and `LANGUAGES` in `www/dosary-panel.js`. Corrections are welcome through a [translation issue](https://github.com/claudiocoliveira/dosary/issues/new/choose).

## ⚙️ Settings

Settings are split into four sections: **General** (appearance, color, language, alert destinations, alert timing and sound), **Medications**, **People** and **Users** (administrators only). On a computer they are tabs; on a phone, Settings opens on a menu of the sections, each on its own page with a back button, and choices such as the layout, color and language are shown as lists.

## 🗂️ Data

| File | Content |
| --- | --- |
| `/config/dosary/doses.csv` | Logged doses (`;` separated, opens in Excel) |
| `/config/dosary/settings.json` | People and their photos, medications, reminders, alert destinations, alert timing, permissions and each account's language |

CSV columns: `id`, `taken_at` (`YYYY-MM-DD HH:MM`, local time), `person`, `medication`, `dose_amount`, `dose_unit`, `status` (`taken` or `skipped`), `notes`, `logged_by`.

Both files are included in Home Assistant backups. If you edit the CSV by hand, keep the `;` separator and the `YYYY-MM-DD HH:MM` dates, and reload the integration afterwards (**Settings › Devices & services › Dosary › Reload**).

Dosary never writes to these files while loading them. If a line of `doses.csv` or the `settings.json` file can't be read (for example after Excel saved the dates in another format or with another separator), the original file is copied next to it as a `.bak` file, left untouched, and Dosary becomes **read-only**: the page and a Home Assistant notification say which file and which lines are affected, and nothing is saved until the file is fixed (or the copy restored) and the integration reloaded.

<details>
<summary>🔌 <b>HTTP API</b></summary>

All endpoints require a logged-in Home Assistant user.

| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/dosary/data` | Entries and settings |
| POST | `/api/dosary/entries` | Log a dose: `{"person", "medication", "taken_at", "dose_amount", "dose_unit", "notes", "status"}`, plus optional `"reminder": {"interval_h", "days"}` |
| PUT | `/api/dosary/entries/{id}` | Update a dose |
| DELETE | `/api/dosary/entries/{id}` | Delete a dose |
| PUT | `/api/dosary/settings` | Replace the settings |
| POST / DELETE | `/api/dosary/reminders/{id}/skip` | Skip the next alert for the calling account: `{"at": "YYYY-MM-DD HH:MM"}` (DELETE restores it) |
| POST | `/api/dosary/medications/rename` | Rename a medication everywhere: `{"from", "to", "merge"}` |
| POST | `/api/dosary/people/update` | Rename a person, change the photo or linked account: `{"name", "new_name", "avatar", "user_id", "merge"}` (`user_id` and `merge` are for administrators only) |
| PUT | `/api/dosary/permissions` | Change permissions (admins only): `{"permissions": {"<user id>": [...]}}` |
| POST | `/api/dosary/test` | Send a test alert |

</details>

## 🧪 Tests

Every push runs two sets of automated tests on GitHub:

- **Server** (`tests/`): validation, reminders and alerts, files, permissions, people, the HTTP API and the translations, against a small stand-in for Home Assistant.
- **Security** (`tests/test_security.py`, `tests/test_storage_safety.py`, `tests/ui/test_ui_security.py`): what each permission allows and refuses on every endpoint, that settings can't be used to grant permissions or link accounts, hostile and malformed requests, oversized text and unsafe photos, ids that try to reach other files, forged notification actions, spreadsheet formulas in names and notes, names and notes that try to run code in the page, damaged or hand-edited data files, concurrent and failed writes.
- **Page** (`tests/ui/`): every layout and color, logging and undoing doses, safety warnings, history filters, details, deleting, exporting to Excel and PDF, each account's language, reminders, settings, photos, permissions, and that every screen size and language fits, in a real browser against a test page.

To run them locally:

```bash
pip install pytest playwright pypdf openpyxl
python -m playwright install chromium
pytest
```

## 🚀 Releasing

The version lives only in `custom_components/dosary/manifest.json` (`"version"`); the server and the page read it from there. To release, change it there, commit, and create a GitHub release with the same number as its tag (for example `v1.19.1`). After an update, if Home Assistant has not been restarted yet, the page shows a banner with both versions.

## 🐞 Issues and ideas

Found a bug or have an idea? [Open an issue](https://github.com/claudiocoliveira/dosary/issues/new/choose). Please leave out names, medications and other personal health details.

## ⚠️ Disclaimer

Dosary is a logging and reminder tool. **It does not give medical advice.** Minimum intervals and daily maximums are whatever you enter; take them from the patient leaflet or your doctor.

## 📄 License

[MIT](LICENSE)
