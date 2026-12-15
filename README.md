# dash-microformats2

dash-microformats2 is a docset for [Dash](https://kapeli.com/dash) with the [microformats2](https://microformats.org/wiki/microformats2) pages of the microformats wiki:

* the objects, like [h-card](https://microformats.org/wiki/h-card) or [h-entry](https://microformats.org/wiki/h-entry), and their properties
* the guides, like the [parsing specification](https://microformats.org/wiki/microformats2-parsing) or the [FAQ](https://microformats.org/wiki/microformats2-faq)

![](screenshot.png)

## Installing

Open the preferences of Dash, switch to `Downloads`, click `+` and enter the feed URL
`https://raw.githubusercontent.com/pfefferle/dash-microformats2/master/microformats2.xml`.

## Build

The build needs Python 3 with the packages from `requirements.txt` (`$ pip install -r requirements.txt`).

`$ ./build.py` downloads the pages to `cache`, generates `Microformats2.docset` and packs `microformats2.tgz`. With `--cached` it uses the pages of the last download.

New pages are added automatically, if they are linked in the wiki. The build fails if the markup of the wiki changed.

## Release

Run the "Release docset" workflow on the `master` branch and enter the new version. It builds the docset from the latest pages, creates the GitHub release and updates `microformats2.xml`, so that Dash offers the update. On any other branch, the workflow only builds the docset and attaches it to the run.

## Licenses

The specs are published under the licenses of their authors, see the individual documents.
