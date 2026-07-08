# Prahari — Flask + SQLite backend

Runs the Prahari PHC app with a real database instead of browser storage.
The database starts **completely empty** — no demo patients, stock,
beds, staff, etc. As soon as you add something in the app (a patient,
a stock item, a bed, an attendance entry...), it gets written to
`prahari.db` and will still be there next time you open the app.

## Run it

```bash
pip install -r requirements.txt
python3 app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## How it works

- `app.py` — Flask server. Serves the app's page and one small API:
  - `GET /api/storage/<key>` — read a piece of data (404 if it doesn't exist yet)
  - `PUT /api/storage/<key>` — save/update a piece of data
  - `DELETE /api/storage/<key>` — remove a piece of data
  - `GET /api/storage` — lists every key currently in the database (debug helper)
- `prahari.db` — a SQLite file created automatically the first time you run
  the app. It has one table, `storage(key, value)`, where `value` holds the
  JSON for that piece of data (patients list, stock list, bed wards, etc).
  Delete this file any time to wipe the app back to empty.
- `templates/index.html` — the app's frontend (unchanged from your upload;
  it already talks to `/api/storage/...` for every read/write).

## Notes

- Every module in the sidebar (Patients, Stock, Suppliers, Footfall,
  Attendance, Beds, Labs, Reorders, Transactions, SMS, Announcements,
  Audit log, Resource requests) is stored this way — nothing is hardcoded
  in the frontend anymore once you start adding real entries.
- The staff/login roster (who's allowed to sign in) is seeded once on
  first run so you can actually log in — that's the only non-empty data.
- To reset everything back to empty, stop the server and delete
  `prahari.db`, then start the server again.
