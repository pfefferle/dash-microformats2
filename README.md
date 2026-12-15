# dash-microformats2

dash-microformats2 is a docset for [Dash.app][] containing the latest [Microformats2 specs](http://microformats.org/wiki/microformats2).

![](screenshot.png)

## Installing

Install by opening Dash.app preferences, switch to `Downloads`, click `+`, and enter the feed URL
`https://raw.githubusercontent.com/pfefferle/dash-microformats2/master/microformats2.xml`.

<a href="dash-feed://https%3A%2F%2Fraw.githubusercontent.com%2Fpfefferle%2Fdash-microformats2%2Fmaster%2Fmicroformats2.xml"><img src="https://img.shields.io/badge/install-docset-green.svg" /></a>

## Build

The scripts need [HTTrack](https://www.httrack.com/) and Python 3 with the packages from `requirements.txt` (`$ pip install -r requirements.txt`).

To rebuild or update this docset run the following commands in the following order:

1. `$ ./sync.sh` to mirror the newest version of the specs to `cache/site`
1. `$ ./rebuild.py` to generate `Microformats2.docset` from the mirrored pages and the files in `static`
1. `$ ./pack.sh` to build the tgz file for a new release

The generated files are not part of the repository. To get the docset without building it, install the feed or download the tgz file of the [latest release](https://github.com/pfefferle/dash-microformats2/releases/latest).

## Release

Run the "Release docset" workflow on the `master` branch and enter the new version. It builds the docset from the live wiki, creates the GitHub release and updates `microformats2.xml`, so that Dash offers the update. On any other branch, the workflow only builds the docset and attaches it to the run.

## Changelog

### 1.2.0

* added support for properties
* removed external dependencies (stylesheets and javascript)

### 1.1.0

* added guides
* added sections

### 1.0.0

* initial version

## Thanks

The [`sync.sh`][] and [`rebuild.py`][] scripts are based on [@willnorris][]' awesome [RFCDash Docset][] versions.

[Dash.app]: http://kapeli.com/dash
[open an issue]: https://github.com/pfefferle/dash-microformats2/issues
[`pack.sh`]: https://github.com/pfefferle/dash-microformats2/blob/master/pack.sh
[`sync.sh`]: https://github.com/pfefferle/dash-microformats2/blob/master/sync.sh
[`rebuild.py`]: https://github.com/pfefferle/dash-microformats2/blob/master/rebuild.py
[@willnorris]: https://willnorris.com
[RFCDash Docset]: https://github.com/willnorris/rfcdash
