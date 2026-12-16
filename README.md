# Docs

This repo contains the documentation source for: <https://docs.foundries.io>

## About

Our docs are written in[reStucturedText](https://docutils.sourceforge.io/rst.html),
with [Sphinx](https://www.sphinx-doc.org/en/master/) serving as the site generator.

We use the [Sphinx PyData Theme](https://pydata-sphinx-theme.readthedocs.io/en/stable/).

## Requirements

Before beginning any work, review the [contributing section](#contributing).

To build the documentation, python3 (3.12 or greater) and `pip3` are required.
All required python modules are listed in `requirements.txt`.
Install them with `pip3 install -r requirements.txt`. _virtual environment recommended_

📌 **NOTE:** After run `pip3 install -r requirements.txt`, restart your terminal or use source to ensure Sphinx is set up.

### Using a Virtual Environment to Provide Requirements

To avoid messing with your system-wide package storage, use `virtualenv`, or the builtin `venv`.
This will set up the necessary environment for sphinx packages and place them here:

```bash

$ sudo apt-get install graphviz python3 python3-virtualenv
$ sudo apt-get install libpango-1.0-0 libpangoft2-1.0-0  # needed only to build the PDF
$ virtualenv -p /usr/bin/python3 venv
$ . ./venv/bin/activate
$ pip install -r requirements.txt
$ pip install -r requirements-pdf.txt  # needed only to build the PDF

```

**NOTE:** You may need to specify the python version when initializing the virtual environment.

## Building the Docs Locally

To build just the html from rst files, from the top directory run:

```bash

$ make html

```

📌 **NOTE:** When you fork this project, make sure to disable the option that allows forking of only the main branch. 
If you overlook this step, you may encounter issues when executing the make html command, as you will be required to 
specify the value via the environment variables `MP_UPDATE_VERSION`.

You can then open `build/html/index.html` in your browser to view the
documentation.

Alternatively, you can run `sphinx-autobuild source build` which will start a server at `http://127.0.0.1:8000/index.html`,
and will rebuild the docs whenever a change is detected.

### Building a PDF

PDFs are built with [sphinx-simplepdf](https://sphinx-simplepdf.readthedocs.io/), which renders with WeasyPrint.
The PDF packages are listed separately in `requirements-pdf.txt`, and WeasyPrint needs the Pango libraries.
Both are installed by the lines marked for the PDF in [Using a Virtual Environment to Provide Requirements](#using-a-virtual-environment-to-provide-requirements).

From the top directory, run:

```bash

$ make simplepdf

```

The PDF is written to `build/pdf/simplepdf/FoundriesFactory_<version>.pdf`.
To set the version in the filename and title, set `MP_UPDATE_VERSION`, for example `make MP_UPDATE_VERSION=97 simplepdf`.
Without it, the version comes from `git describe`.

## Contributing

### Before Working on Documentation

You **must** use a fork rather than working on a `foundriesio/docs` branch.
Branch names should be descriptive and in the imperative (what you *will* do):

```bash
git checkout -b spell-check-everything
```

Before you start, check the default branch to see the if the issue is still relevant.

> The published pages reflect the documentation as of the latest release.
The change may exist and will show up in the next release.

#### Internal Contributions

For internal contributions, check Jira to make sure someone else is not already working on the issue.

> If there is no open issue, should there be one?
If the fix is going to take more than 30 minutes, consider opening one.

#### Public Contributions

We recommend opening an issue on GitHub first; we will likely tell you to go for it!

### Working on Documentation

For new pages, first look for an appropriate template under `templates/`

Use spelling and grammar checks and ask a technical writer if you have questions.
Consult the [style guide](https://foundriesio.atlassian.net/wiki/spaces/ID/pages/2392067/Foundries.io+Style+and+Communication+Guide).

You can also "lint" the document, though this will also be done as a GitHub action upon opening a Pull Request (PR).
[Install vale](https://vale.sh/docs/vale-cli/installation/), and from this directory run:

```bash
vale sync
vale <PATH/FILE>
```

:exclamation: make sure you are using Vale 2.16.0 or greater

#### Custom Prev/Next

To configure a page to have a different prev or next link,
add the appropriate metadata to the top of the file:

`:prev_link: <path to page>.html`
`:prev_title: < title of link, can be anything>`

For "next" use `next_link` and `next_title`.

#### Screenshots and Diagrams

Visual assets can be found in `source/_static`.
Directory structure is `<section>/<subsection>/<image.png>`.
Depth should be limited to one nested header. For example:
`getting-started/signup/build.png`

Any image used by the theme, such as the logo, go directly under `_static`.

If an image is used more than once, it should be placed in the section folder which appears first in the ToC.


#### Opening a Pull Request

Before pushing, check locally:

- links; `make linkcheck`
- html; `make html`
- lint: `vale <path_to_file(s)>`

When opening a PR, add "documentation team" for your reviewer if possible.
For any changes that reflect changes to how the FoundriesFactory™ Platform is used/interacted with—the majority—please add the Customer Success team.
Someone from the documentation team will merge it once reviews are in and suggestions considered.
The [PR template](.github/pull_request_template.md) has additional steps that can speed up the process.

