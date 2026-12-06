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
