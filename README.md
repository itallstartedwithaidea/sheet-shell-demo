# Sheet Shell Demo

Run a few commands from a Google Sheet. The sheet calls one Cloud Function, `shellRunner`, which does the work.

| Value in cell A2 | What happens |
|------------------|--------------|
| `make_zip` | Zips the function's source files in `/tmp` |
| `email alice@example.com` | Emails that ZIP through Gmail |
| anything else | Echoes the text back, so you can check the connection |

## What you need

- A Google Cloud project with Cloud Functions turned on, and the [gcloud CLI](https://cloud.google.com/sdk/docs/install)
- A Gmail [App Password](https://support.google.com/accounts/answer/185833), only for the `email` command

## Files

```
.
├── main.py            # Cloud Function entry point
├── utils/emailer.py   # Gmail helper
├── master.sh          # Deploys the function
├── .env.example       # Settings to copy to .env
└── requirements.txt
```

## Set up

1. Copy the settings file and fill it in. Git ignores `.env`, so your password stays on your machine.

   ```bash
   cp .env.example .env
   ```

2. Deploy. The script prints the function's URL.

   ```bash
   ./master.sh
   ```

3. In your Google Sheet, open **Extensions > Apps Script** and paste this in. Replace the URL.

   ```javascript
   const ENDPOINT = 'https://REGION-PROJECT.cloudfunctions.net/shellRunner';

   function onOpen() {
     SpreadsheetApp.getUi().createMenu('Shell')
       .addItem('Run A2', 'runShell')
       .addToUi();
   }

   function runShell() {
     const sheet = SpreadsheetApp.getActiveSheet();
     const command = String(sheet.getRange('A2').getValue()).trim();
     if (!command) return;
     const secret = PropertiesService.getScriptProperties().getProperty('SHARED_SECRET');
     const res = UrlFetchApp.fetch(ENDPOINT, {
       method: 'post',
       contentType: 'application/json',
       headers: { 'X-Shared-Secret': secret },
       payload: JSON.stringify({ command }),
       muteHttpExceptions: true
     });
     sheet.getRange('B2').setValue(res.getContentText());
   }
   ```

4. In Apps Script, open **Project Settings > Script properties** and add `SHARED_SECRET` with the value from your `.env`. The function refuses calls without it.

## Remove it

```bash
gcloud functions delete shellRunner --gen2 --region us-central1
```

MIT License, no warranty.
