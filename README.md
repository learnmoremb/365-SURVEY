# ZESA 2026 Stakeholder Satisfaction Survey

This is the Django app for the survey. It covers the respondent's path through the survey and a staff results dashboard that scores the SSI.

## Run locally

```
python manage.py migrate
python manage.py runserver
```

Then open http://localhost:8000. To see responses, create an admin user with `python manage.py createsuperuser` and go to `/admin/`.

## Run with Docker

```
cp .env.example .env      # then fill in the three secrets
docker compose up -d --build
docker compose exec web python manage.py createsuperuser
```

Then open http://localhost:8000. This runs gunicorn with PostgreSQL; migrations run on every start. To test over plain http, set `DJANGO_SECURE_COOKIES=false` in `.env`. On a server, put nginx with HTTPS in front and have it pass `Host` and set `X-Forwarded-Proto`.

Responses live in the `pgdata` volume. `docker compose down` keeps them; `docker compose down -v` **deletes them**.

## Where things are

| File | What it holds |
|---|---|
| `survey/questions.py` | The whole questionnaire, word for word from the 2026 document, plus the routing rules |
| `survey/shona.py`, `survey/ndebele.py` | The Shona and isiNdebele wording, keyed by the English text. Correct a translation here |
| `survey/templates/survey/_privacy_sn.html`, `_privacy_nd.html` | The privacy page in Shona and isiNdebele |
| `survey/language.py` | The language choice (cookie `zesa_lang`) and translation helpers |
| `survey/headlines.py` | The verified positive headlines on the landing-page timeline (2026 only) |
| `survey/timeline.py` | Positions on the 1 Jan – 31 Dec axis for the wide, compact and single-lane layouts |
| `survey/validation.py` | Server-side checks that each part is filled before moving on |
| `survey/views.py` | The flow: landing → start (consent + email) → A → B/C/D → E → thank you |
| `survey/static/survey/css/survey.css` | Izitho tokens from `design.pdf`, plus the ZESA crest colours |
| `survey/static/survey/js/survey.js` | Live progress, choice limits, "Other" fields, collapsing answered sets, autosave, device code |
| `survey/static/survey/fonts/` | Montserrat packaged with the app (SIL Open Font License, see `OFL.txt`) |

## Results dashboard

Staff open `/dashboard/` after signing in at `/admin/` (the account needs "Staff status"). It shows the 2026 Stakeholder Satisfaction Index and the supporting measures from the document's index method, split into tabs: Overview (headline, responses, NPS), Customers, Locations, Business, Stakeholders, Priorities (with the latest comments) and Fieldwork (who took part, fieldwork quality). The open tab is kept in the address, such as `/dashboard/#locations`, and survives applying filters.

| Section | Charts |
|---|---|
| Headline | Overall SSI and what it means, Customer Satisfaction Index, Stakeholder Relationship Index, % satisfied (B9.1), NPS (B9.4 and D11) |
| Responses | Running total by day (line); respondent type (pie) |
| Customer service standards | Score by dimension B1–B8 with weights; domestic and business compared; rating mix per dimension; index by customer class; B9.1, B9.2, B9.3 |
| By location | OpenStreetMap depot map: click a depot (or its name in the depot table) to see its index ± margin, responses, % satisfied, NPS, stakeholder index, B1–B8 scores and top E3 priorities; index by region; table of all depots |
| Net Promoter Score | Detractors, passives and promoters for customers and stakeholders |
| Business customers (Part C) | Item scores, cost of an hour without power, how interruptions were handled. Reported separately, not in the index |
| Other stakeholders (Part D) | Item scores; who responded |
| Priorities and awareness | E3 priorities, E6 channels, E4, E5 (correct answer: a fault) |
| Who took part, fieldwork quality | Age, A4 type, sample size against the 30-per-group minimum, rushed and repeated responses, contact requests |

- **Filters:** respondent type and region. **Download CSV** exports every figure on the page with the same filters.
- **Sample data:** choose "Sample data" to preview the charts with generated responses. They are made in memory and never saved. The page says clearly when it is showing them.
- Every chart has a tooltip and a "Show as table" view. The style follows Lucid's dashboard templates: rounded bars on pale tracks, progress rings on the headline figures, and tinted section banners.

| File | What it holds |
|---|---|
| `survey/analytics.py` | The SSI calculation (steps 1–5 of the index method) and every supporting measure |
| `survey/dashboard.py` | The dashboard and CSV views (staff only) |
| `survey/demo.py` | The sample responses |
| `survey/geo.py` | Approximate depot locations. Check them against ZESA's records before publishing |
| `survey/static/survey/js/dashboard.js` | The chart templates: bars, stacked bars, columns, pie and line, plus the depot map (Leaflet 1.9.4 from unpkg, OpenStreetMap tiles; the staff browser needs internet access for both) |

Weights can be changed in `config/settings.py` before fieldwork, then kept fixed. Each one defaults to the document's proposal:

| Setting | Default |
|---|---|
| `SSI_DIMENSION_WEIGHTS` | B1 20, B2 20, B3 15, B4 15, B5 10, B6 5, B7 5, B8 10 |
| `SSI_SEGMENT_WEIGHTS` | `{"customers": 80, "stakeholders": 20}`, the document's example |
| `SSI_CLASS_WEIGHTS` | Not set, so every customer counts equally. Set shares such as `{"domestic": 60, "commercial": 15, …}` once customer base or revenue shares are agreed |
| `SURVEY_RUSHED_SECONDS` | `180`. A response finished faster than this counts as rushed |
| `SURVEY_EXCLUDE_RUSHED` | `True`. Rushed responses are left out of every score (the document says to screen them out). They still count under fieldwork quality and in the running total |

Beyond the five steps, the dashboard and CSV also give:

- **95% margins of error** on the SSI, both indices, every dimension, customer class, region and depot, % satisfied and NPS. Means use 1.96 × standard error; weighted indices combine the groups' standard errors by their weights; NPS uses the variance of a difference of two shares.
- **What drives overall satisfaction:** each dimension's correlation with B9.1, scaled into suggested weights beside the set weights. Step 3 of the document suggests deriving the weights this way. It is advice for fixing the weights before launch and never changes the index.

## Steps and routing (from A4)

Respondents see only three numbered steps: 1 (About you), 2 (their main questions) and 3 (Your views). Which parts make up step 2 is decided in the background:

| Respondent type | A4 answers | Parts |
|---|---|---|
| Domestic customer | Domestic; Schools, clinics and other institutions | A, B, E |
| Business customer | Agricultural, Commercial, Mining, Industrial | A, B, C, E |
| Stakeholder | Regulator, Supplier, Media, Government department, Local authority, Other | A, D, E |

If someone picks "Under 18" for A1, the survey thanks them and ends.

## Languages

Respondents choose English, ChiShona or isiNdebele with the switch at the top of every survey page. To add a language, copy `ndebele.py`, add it to `TABLES` and `LANGUAGES` in `survey/language.py`, and add its privacy page. Changing language part-way keeps their answers. Answers are stored as the same codes in both languages, so results combine; typed answers stay in the language they were written in. News headlines on the landing page and the staff dashboard are English only.

## One response per person

- **Email:** required at the start. Only a keyed SHA-256 hash is stored, in `Participant`, and never alongside the answers. Each email can submit once.
- **Device:** a random code is kept in a cookie and in localStorage. Each device can submit `SURVEY_MAX_RESPONSES_PER_DEVICE` responses (default 3), because phones and depot tablets are often shared.
- **Data cleaning:** every `Response` stores a hashed device code (`device_hash`) and `device_response_no` (1, 2, 3 …). In the admin, filter Responses by "Device used more than once". Every blocked attempt, whether a repeated email or a device over its limit, is logged in `DuplicateAttempt`.
- **E7 contact details:** optional. They go in their own table, `ContactRequest`.

## Server settings (environment variables)

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Required in production |
| `DJANGO_DEBUG` | Set to `false` in production |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | For example `https://survey.zesa.co.zw` |
| `DJANGO_SECURE_COOKIES` | Default `true` in production. `false` only to test over plain http |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` | Use PostgreSQL. SQLite is used when these are unset. |
| `SURVEY_EMAIL_PEPPER` | Secret for the email hash. Keep it the same for the whole month. |
| `SURVEY_CLOSES` | Closing date, default `2027-01-31` |
| `SURVEY_MAX_RESPONSES_PER_DEVICE` | Default `3` |

On Ubuntu, run it with gunicorn behind nginx, using PostgreSQL rather than SQLite (`pip install gunicorn psycopg`), then run `python manage.py collectstatic`.

Bump `ASSET_VERSION` on each deploy so browsers load the new CSS and JS.
