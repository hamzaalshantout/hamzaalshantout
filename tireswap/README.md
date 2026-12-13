# TireSwap · Python prototype

A Flask and SQLite prototype for a mobile tire swap service. I defined the scheduling rules and customer flow based on my experience running the service. I used AI assistance for implementation. The [live site](https://mobile-tire-swap-gta-27.soundpepper9.chatgpt.site/) runs a separate JavaScript and SQL implementation.

## How a request works

1. Choose one of 12 daily one-hour slots from 8 a.m. to 8 p.m. Toronto time.
2. Enter the vehicle, rim status, contact information and neighbourhood.
3. Save the status link. The owner reviews the request and can approve it or release the slot by declining.

A unique index on the date and hour prevents two active requests from holding the same time. It excludes declined requests so the slot can reopen.

## Run locally

With Python 3.10 or newer, open PowerShell in this folder and run the following in a virtual environment.

```powershell
python -m pip install -r requirements.txt
$env:BOOKING_OWNER_PASSWORD = Read-Host "Local test password" -MaskInput
python app.py
```

The masked prompt requires PowerShell 7 or newer. On other shells set the environment variable BOOKING_OWNER_PASSWORD before starting Flask.

Open [the local form](http://127.0.0.1:5000/) and [the owner dashboard](http://127.0.0.1:5000/owner). Use fictional details. Submit a request, check that the time disappears, decline it and check that the time returns. The local database stays on your machine. Status updates appear on the booking link.
