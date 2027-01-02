# ANI Alerts

The public site for ANI Alerts: tracking changes to Australian government websites.

`index.html` is the page. Each file in `batches/` is one published batch, and `batches/index.json` lists them, newest first.

`about.html`, `coverage.html` and `foi-weekly.html` share `page.css`. When a site is switched on or paused in ANI, update the list in `coverage.html` and the number of government bodies in the `index.html` intro.

`keywords.json` is the list of keywords for the keyword menu and search. `also` holds other words that find a keyword, and `"menu": false` keeps it out of the menu, though typing still finds it. Each card in `batches/` has a `keywords` list of two to five of those exact names, and `build_cards.py` stops if the count is wrong or a name is not listed. A card can also have a `search` list: words that find it when typed but are not shown on it. A link such as `https://www.anialerts.com/?k=PFAS` opens the site on one keyword.

Every published card also has its own page at `c/<slug>/`, for sharing. After adding or changing a batch, run `python3 build_cards.py` and commit the `c/` and `batches/` folders. The script gives new cards a `slug` (their ANI ID) and leaves existing ones alone. Never change a published card's `slug`: it is the public link.
