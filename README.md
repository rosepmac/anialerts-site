# ANI Alerts

The public site for ANI Alerts: tracking changes to Australian government websites.

`index.html` is the page. Each file in `batches/` is one published batch, and `batches/index.json` lists them, newest first.

`about.html`, `coverage.html` and `foi-weekly.html` share `page.css`. When a site is switched on or paused in ANI, update the list in `coverage.html` and the number of government bodies in the `index.html` intro.

Every published card also has its own page at `c/<slug>/`, for sharing. After adding or changing a batch, run `python3 build_cards.py` and commit the `c/` and `batches/` folders. The script gives new cards a `slug` (their ANI ID) and leaves existing ones alone. Never change a published card's `slug`: it is the public link.
