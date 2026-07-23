# Maskan Ventures

A Django-powered real estate homepage for verified land and rural property listings across Kenya.

## Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_listings   # loads sample placeholder listings
python manage.py createsuperuser # optional, for /admin/
python manage.py runserver
```

Visit http://127.0.0.1:8000/

## Structure

- `listings/` — Django app: models (Property, Testimonial, PartnerLogo), views, admin, seed command
- `templates/base.html` — shared navbar + footer
- `listings/templates/listings/` — home, search results, property detail pages
- `static/css/style.css` — earthy/modern design system (green + gold palette)
- `static/js/main.js` — mobile nav toggle + featured carousel

## Notes

All listing data is placeholder content (sample Kenyan counties, picsum.photos images) — replace via Django admin (`/admin/`) or by editing `listings/management/commands/seed_listings.py` with real listings, then re-run `seed_listings`.

## Admin / CRM Dashboard

Visit `/admin-panel/login/` (staff only). After running `seed_listings`, log in with:

- **Username:** `admin`
- **Password:** `MaskanAdmin2026!` (change immediately via `/admin/` or `manage.py changepassword admin`)

Two sample agents are also seeded (`jane.mwangi`, `brian.otieno`, password `MaskanAgent2026!`).

Note: `/admin-panel/` is the staff dashboard (this section). `/account/` is a separate, unrelated area for public buyer accounts (signup/login/favourites — see "Buyer Accounts" below).

Dashboard features:
- **Listings** — add/edit/archive/delete properties, with a click-to-place-pin Leaflet map for setting coordinates
- **Top Picks** — toggle which listings appear in the homepage Featured carousel and choose the single Editor's Top Pick
- **Leads (CRM)** — view inquiries submitted from the public site (homepage contact form + property inquiry forms), filter by status/agent, assign an agent, update status, and log notes
- **Users** (`/admin-panel/users/`) — manage buyer accounts: search/filter by status, add a buyer manually (creates a login with an auto-generated temporary password shown once), edit their details, activate/deactivate
- **Agents** (`/admin-panel/agents/`) — manage property staff: search, add an agent (creates a staff login the same way as Users), edit profile/workload, activate/deactivate (deactivating also blocks their dashboard login)

Public lead capture: the homepage `#contact` section and each property detail page have inquiry forms that create `Lead` records automatically, tagged with their source.

## Land Filters

The `/search/` page supports filtering by county, location, property type (Residential, Ranch, Farm, Commercial, Recreational), min/max price, and min/max acreage. The homepage hero search bar offers a quick county/location/type/max-price search.

## Resource Center / Blog

`/resources/` lists published guides, filterable by category (Buying Guides, Zoning & Land Use, Due Diligence, Financing & Investment, Legal & Title, General). Each guide has its own page at `/resources/<slug>/`. Manage guides from the dashboard at `/admin-panel/articles/` — write, edit, publish/unpublish, or delete.

A free downloadable **Due Diligence Checklist PDF** (mineral rights, water rights, easements, zoning, title, survey, environmental, and financial checks) is available at `/resources/downloads/due-diligence-checklist.pdf`, linked prominently from the Resource Center and every guide page.

## Buyer Accounts

Public signup/login at `/account/signup/` and `/account/login/`. Once signed in, buyers get a full account dashboard at `/account/`:

- **Profile** (`/account/profile/`) — edit personal info, change password, set notification preferences.
- **Favourites** (`/account/favourites/`) — heart-toggle any listing, organize into custom folders.
- **Saved Searches & Alerts** (`/account/saved-searches/`) — save a filtered search from `/search/`; a signal automatically creates an in-app notification whenever a new active listing matches an active saved search.
- **Notifications** (`/account/notifications/`) — bell icon in the account sidebar shows unread count.
- **Viewing History** (`/account/history/`) — automatically logged whenever a signed-in buyer opens a property detail page.
- **Inquiries** (`/account/inquiries/`) — every message sent via the homepage contact form or a property's "Send Inquiry" form is tracked here if the buyer is signed in.
- **Appointments** (`/account/appointments/`) — book an in-person visit or virtual tour from any property detail page; cancel from the account dashboard.

## Map View & Area Insights

`/map/` plots all active listings on an interactive Leaflet map (filterable by county), with insight cards showing listing count, average price, average size, and average price per acre for the current filter.

## Comparison Tool

Check the compare box on any property card (up to 4 at once) — a floating tray appears site-wide with a "Compare Now" button linking to `/compare/?ids=...`, which renders a full side-by-side comparison table.

## Finance & Investment Tool

`/finance/` is a standalone loan/mortgage calculator paired with a land appreciation & ROI estimator — pick any active listing (or enter a custom price) to see estimated monthly loan repayments, total interest, projected future value at an assumed annual appreciation rate, projected price per acre, and a combined "Projected Equity Outcome" (remaining loan balance vs. projected equity vs. cash-on-cash return). A compact version of the same calculator, pre-filled with that listing's price and acreage, appears in the sidebar of every property detail page and links back to the full tool via `/finance/?property=<slug>`. All math runs client-side (`static/js/finance.js`) — no server round-trip — and is for planning purposes only, not financial advice.

## Sold Listings

Staff can mark a listing "Sold" from `/admin-panel/listings/`. Sold properties stay visible on the public site with a SOLD ribbon, are excluded from the inquiry/booking forms (replaced with a "similar listings" prompt), and are clearly marked in a buyer's Favourites, Viewing History, and Compare views.

## Recent fixes & additions

- **Phone required at signup.**
- **Listing photo uploads** — dashboard listing form now accepts a direct photo upload (`Property.photo`) in addition to the external Image URL field; uploaded photos take priority everywhere on the site via `Property.display_image_url`. Uploaded files are stored under `media/listings/`.
- **Favourite heart & compare checkbox repositioned** — they previously overlapped the Verified/Type badges; the heart button is now larger and sits in its own row, and both are only styled correctly now that `account.css` loads on every page (see below).
- **Compare tray now actually floats** — it's a centered, rounded floating pill above the page bottom rather than flowing after the footer.
- **Root cause of the above two: `account.css` wasn't loading on public pages.** It's now linked in `templates/base.html` unconditionally, alongside `style.css`.
- **Email verification for new buyer signups** — new accounts are created inactive; a verification email (console backend by default, real SMTP configurable via `.env`) must be clicked before the account can log in. See `/account/verify/resend/` to request a new link.
