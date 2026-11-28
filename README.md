# herdr-releases

The update feed for this fork of Herdr: the Herdr desktop app
([herdr-app](../../../herdr-app)) and its core
([herdr-core](../../../herdr-core)). GitHub Pages serves this repository; both
programs read their updates from it. The downloads themselves are the GitHub
releases of those two repositories.

Install on Linux (x86_64):

    curl -fsSL https://pixellifetime.github.io/herdr-releases/app/install.sh | sh

`scripts/feed.py` writes the files from the latest releases, and
`.github/workflows/feed.yml` runs it every 30 minutes. Don't edit `app/` or
`core/` by hand.
