# ReportForge - Launch Checklist

## Phase 1: Publish the app (free, ~20 min)

Files that MUST be in the GitHub repo:

```
app.py                  <- the app
core/                   <- all 6 files inside it
requirements.txt        <- so Streamlit Cloud installs the libraries
sample_data/messy_sales.csv   <- demo file visitors can test with
README.md
.gitignore
```

Steps:
1. Create a GitHub account (github.com) if you don't have one.
2. Create a new PUBLIC repo named `reportforge`.
3. Upload the files above (or use git push).
4. Go to https://share.streamlit.io -> sign in with GitHub -> "Create app".
5. Pick the repo, branch `main`, main file `app.py` -> Deploy.
6. You now have a public URL like: https://reportforge.streamlit.app

## Phase 2: Gumroad product (free, ~30 min)

1. Sign up at https://gumroad.com (choose a payout method later).
2. New product -> type: "Digital product".
3. Name: `ReportForge - Messy Spreadsheet to Professional Report in Seconds`
4. Price: $19 (one-time). You can add a $9/mo membership tier later.
5. In product Content: paste the app URL + a short "how to activate" note.
6. Settings -> check "Generate a unique license key per sale".
7. Copy the PRODUCT ID from the same settings page.

## Phase 3: Connect license verification (~10 min)

1. In Streamlit Cloud: your app -> Settings -> Secrets, add:
   GUMROAD_PRODUCT_ID = "paste-your-product-id"
2. In app.py find the TODO line (sidebar "Buy a license" button) and replace
   https://gumroad.com with your real product URL, e.g.
   https://yourname.gumroad.com/l/reportforge
3. Push the change to GitHub - Streamlit redeploys automatically.
4. TEST: buy your own product (set price to $0 temporarily), get the license
   key from the receipt email, activate it in the app sidebar.

## Phase 4: Marketing loop (daily, 15 min)

- Post 1 short video/day (TikTok, X, Instagram Reels, YouTube Shorts).
- Formula: 3 sec problem (scrolling through a nightmare spreadsheet) ->
  10 sec solution (upload -> click -> beautiful PDF) -> CTA (link in bio).
- Use sample_data/store_orders.xlsx as the "nightmare file" on screen.
- Answer spreadsheet questions on Reddit (r/smallbusiness, r/accounting,
  r/ecommerce) and mention the tool only when genuinely relevant.
- Track: video views -> app visits -> free reports used -> sales.

## Success metric

50 sales x $19 = $950/month. At a typical 1-2% visitor-to-buyer rate you
need ~3,000-5,000 app visitors/month. One viral short can cover that.
