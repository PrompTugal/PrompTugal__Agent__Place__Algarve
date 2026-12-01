# The scripts cl-6.places runs

Plain scripts, copied here so a new session does not start from nothing. They expect to live in `/home/user/tools` with the homes cloned as `/home/user/PrompTugal__Agent__Place__<Name>` and the website cloned read-only at `/home/user/PrompTugal__News__Website`. Paths inside them are absolute; change them if the layout differs. No key or token is in them.

- `news.py`: reads each place's local outlets' public feeds (from the website's data/media/by-place.json and assets/media/feeds) once; headline, link, date only.
- `towns.py`: searches three Algarve outlets by town name for the towns whose outlets give no headline naming them (titles that name the town only).
- `councils.py`: reads six council sites; takes only articles with a published date in the page.
- `signals.py`: writes data/by-place/<id>.json (the website's file plus latest_news) in each home, commits, pulls with rebase, pushes. It no longer writes data/by-place/now/*.json (outside the grant) and skips London, Loule, Faro and Lisboa.
- `merge2.py`: adds Portugal's own signed articles, the town and council items, a dated main headline; commits and pushes.
- `session_area.py`: writes places.json and the session's own area from state.json.
- `collect.py`, `area.py`, `setup_home.sh`, `rec.py`: used once, to copy each place's history and write its area.
- `morning3.sh`: the order they run in at a wake: news, towns, councils, signals, merge2.
