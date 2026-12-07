# Markets By Manithan - style guide for daily cards

Account: @marketsbymanithan (Instagram). Audience reads Malayalam. Educational/news only.

## Files
- templates/icon_white.png : white logo icon (put it in the same folder as the HTML you render)
- templates/brief-sample.html : sample daily market brief card (1080x1350)
- templates/carousel-slide1..6-sample.html : sample company-news carousel (hook, 4 story slides, closing)
Copy these, replace the text and numbers, keep the CSS/layout identical day to day.

## Rendering
google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=1080,1350 --screenshot=out.png file:///path/file.html
Fonts: Anton (English headlines/numbers), FreeSans bold (Malayalam), DejaVu Sans (footers). Always LOOK at every PNG: no text overlapping the watch box/footer, pager not wrapped, no cut-off Malayalam, no big empty areas (use stat tiles on short slides).

## Content rules
- Simple Malayalam mixed with common English finance words; numbers/tickers/company names in English.
- NEVER buy/sell/hold calls, targets, predictions or tips. "INVESTOR WATCH" = what to watch, never what to do.
- Anything not confirmed as done (planned block deals etc.) is worded as reported/planned: "റിപ്പോർട്ടുകൾ പ്രകാരം".
- Every card has a source line; closing slide has the Malayalam disclaimer; brief card footer has a short disclaimer. No emojis.
- Search results often show the same date from the previous year: use only pages that state today's full date incl. year. Confirm each index close in 2 sources; if sources disagree on a number, leave it out.

## Publishing workflow
Cards are committed to cards/YYYY-MM-DD/ in this public repo and served to Buffer by raw.githubusercontent.com URLs. Buffer posts are saved as DRAFTS only; the owner approves in chat and Claude then schedules (suggested IST times: brief 18:30, carousel 20:30).

## Card kit v2 (current design, minimal and illustrative)
Use `cardkit/build_cards.py` instead of the old templates/ HTML (those stay as reference only).
1. Write `content.json` like `cardkit/samples/content-2026-12-04.json` (brief + carousel slides: hook, story..., closing).
2. Run `python3 cardkit/build_cards.py content.json OUTDIR` -> OUTDIR/brief.png, slide1.png ... (1080x1350).
3. LOOK at every PNG. If text overflows, shorten the wording (brief: max 4 bullets of ~2 lines; story: 2-3 points) and rebuild.
Slide 1 of the daily news carousel is an "index" slide (title, one-line sub, 3-5 items each with icon, company, short curiosity hook; numbers 02.. are the slide numbers of the stories, so keep the order identical). Evergreen educational carousels also start with an "index" slide: kicker "ഇന്ന് പഠിക്കാം", title = the hook question, items = the 3-4 things the post explains (put a short label like "WHAT IT IS" in the "company" field, a curiosity hook line in "hook"), numbered by slide.
Rules: every story slide has one `jargon` box (term + simple Malayalam meaning) for the hardest word on that slide; give the why and what-it-means, not just the headline; icons: factory car shield drone bank chart_up chart_down rupee laptop bolt globe building pill.
Company logos: drop a PNG/SVG into `cardkit/logos/` (e.g. paras.png) and set "logo": "paras.png" on that slide; without a file a ticker monogram badge is drawn. Only use logo files the owner has supplied; do not download logos from the web.
