#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import os
import subprocess
import sys

from os.path import abspath, dirname, join
from urllib.request import urlopen

# -- Foundries.io configuration -------------------------------------------

# WARNING: you must run a clean build if you change this variable!
#
# sphinx-build cannot detect the dependency change, and using its -D
# option to override would only take effect after this file is
# loaded. That's too late to have any effect on |version| and |release|.

mp_version = os.environ.get('MP_UPDATE_VERSION')
lmp_build = os.environ.get('LMP_BUILD')

if mp_version is None or mp_version == "":
    try:
        git_version = subprocess.check_output(['git', 'describe', '--tags'])
    except subprocess.CalledProcessError:
        print('Error: no MP_UPDATE_VERSION and not in git.',
              file=sys.stderr)
        print('Refusing to guess the subscriber version.',
              file=sys.stderr)
        sys.exit(1)
    enc = sys.getdefaultencoding()
    try:
        mp_version = 'git-' + git_version.decode(enc).strip()
    except UnicodeDecodeError:
        print("Error: Can't decode git version", git_version, 'with encoding',
              enc, file=sys.stderr)
        sys.exit(1)

if lmp_build is None:
    with urlopen('https://api.foundries.io/projects/lmp/builds/latest/?promoted=1') as resp:
        lmp_build = json.loads(resp.read().decode())['data']['build']['build_id']

print('LMP build number is %s' % lmp_build)

# Check if this is being run by the CI for a pull request
pr = os.environ.get('PR')
if pr is None:
    pr = 'False'
# Tags to append to the version, if any.
# (This doesn't affect links to artifacts.)
mp_tags = ''
if mp_version.startswith('git-') or mp_version == 'dev':
    if pr == 'False':
        mp_tags = 'local-dev'
    else:
        mp_tags = 'dev'

# -- Search Configuration ------------------------------------------------

meilisearch_index_key = os.environ.get('MEILISEARCH_INDEX_KEY')
meilisearch_search_key = os.environ.get('MEILISEARCH_SEARCH_KEY')
meilisearch_host = os.environ.get('MEILISEARCH_HOST_URL')

if not meilisearch_index_key or not meilisearch_host or not meilisearch_search_key:
    search_version = 'default'

else:
    if mp_tags == 'dev' or mp_tags == 'local-dev':
        search_version = 'dev'

    else:

        import meilisearch

# Using Api key restricted to get/indexes, then seeing if the index exists.
# This means an empty index must be created prior to deploying a new version.
# If no index exists, the default Sphinx search will be used.
        client = meilisearch.Client(meilisearch_host, meilisearch_index_key)
        results = client.get_raw_indexes()

# A very un-python loop, but it works
        i=0
        index_name = 'default'
        while i < len(results["results"]) and index_name != mp_version:
            index_name = results["results"][i]["uid"]
            i += 1
        if index_name == mp_version:
            search_version = mp_version
        else:
            search_version = 'default'

#-- Get version used for link to offline docs page -----------------------------

if mp_version.startswith('git-') or mp_version == 'dev':
    gh_release = 'releases'
else:
    gh_release = 'releases/tag/mp-' + mp_version

# This release's folder on the docs site; local builds use the latest release.
if mp_version.startswith('git-'):
    docs_url = 'https://docs.foundries.io/latest/'
else:
    docs_url = 'https://docs.foundries.io/' + mp_version + '/'

adobe_analytics_url = os.environ.get('ADOBE_ANALYTICS_URL');

#-- pass vars to template engine's context ------------------------------------

html_context = {
    'search_version': search_version,
    'meilisearch_host': meilisearch_host,
    'meilisearch_search_key': meilisearch_search_key,
    'gh_release': gh_release,
    'adobe_analytics_url': adobe_analytics_url,
    'adobe_analytics_base_section': 'qc:foundriesdocs:',
}

# -- General configuration ------------------------------------------------

# Derive the subscriber tags to use for this build from the
# corresponding version information.
if mp_version.startswith('git-') or mp_version == 'dev':
    docker_tag = 'latest'
else:
    docker_tag = mp_version

# And likewise for repo and west manifests (which have a different tag
# namespace than the project tags, that happens to mostly match the
# docker tags.)
manifest_tag = ('refs/tags/' + docker_tag if docker_tag != 'latest'
                else 'refs/heads/master')

# If extensions (or modules to document with autodoc) are in another directory,
# add these directories to sys.path here. If the directory is relative to the
# documentation root, use os.path.abspath to make it absolute, like shown here.
#parent_dir = dirname(dirname(abspath(__file__)))
#sys.path.insert(0, join(parent_dir, 'extensions'))

# The short X.Y version.
version = mp_version
# The full version, including alpha/beta/rc tags.
release = mp_version + mp_tags

# -- Include Sphinx extensions ------------------------------------------------
extensions = [
    'sphinx.ext.intersphinx',
    'sphinx.ext.ifconfig',
    'sphinx_design',
    'sphinx_copybutton',
    'sphinx_reredirects',
    'sphinx.ext.graphviz',
    'sphinx_new_tab_link',
    'sphinxcontrib.mermaid',
]

#-- copy button config ---------------------------------------------------------

copybutton_exclude = '.linenos, .gp, .go'

#-- Linkcheck config -----------------------------------------------------------

sphinx_tabs_valid_builders = ['linkcheck']
linkcheck_retries = 2
linkcheck_anchors_ignore = ['L189-L192']
linkcheck_allow_unauthorized = True
# Links that shouldn't get checked for validity
linkcheck_ignore = [
    r'http://localhost:\d+/?',
    'http://YOUR_DEVICE_IP:8080',
    'http://YOUR_WORKSTATION_IP:8000',
    'http://.*[.]local',
    'http://your-device-ip-address/',
    r'https://source.foundries.io/*',
    r'https://elinux.org/.*',
    r'https://www.tcpdump.org/.*',           # ditto
    r'https://www.wireshark.org/.*',         # ddos protection
    r'https://github.com/foundriesio/*', # rate limits, other issues
    r'https://api.foundries.io/*',
    r'https://www.nxp.com/*', # slow, frequently leads to time outs
    r'https://sourceforge.net/.*', # 403 error
    r'https://www.freedesktop.org/.*', # uses __goaway_challenge, which hinders automatic traffic
    r'https://uefi.org/.*', # Also fails due to bot protection
    'https://www.nsa.gov/portals/75/documents/what-we-do/cybersecurity/professional-resources/csi-uefi-lockdown.pdf', # 403 error
    'https://media.defense.gov/2020/Sep/15/2002497594/-1/-1/0/CTR-UEFI-Secure-Boot-Customization-UOO168873-20.PDF', # 403 error but will work for end user
    'https://codeburst.io/mutual-tls-authentication-mtls-de-mystified-11fa2a52e9cf',
    r'https://git.yoctoproject.org/.*', # 403 error, bot protection
    r'https://layers.openembedded.org/.*', # 403 error, bot protection
]
# Time in seconds to wait for a response. May result in false errors, but also keeps things from timing out
linkcheck_timeout = 10

# Add any paths that contain templates here, relative to this directory.
templates_path = ['_templates']

# The suffix(es) of source filenames.
source_suffix = '.rst'

# The master toctree document.
master_doc = 'index'

# General information about the project.
project = 'FoundriesFactory'
copyright = '2017-%Y, Foundries.io, Ltd'
author = 'Foundries.io, Ltd.'


# The language for content autogenerated by Sphinx. Refer to documentation
language = 'en'

# List of patterns, relative to source directory, that match files and
# directories to ignore when looking for source files.
exclude_patterns = ['user-guide/flashing/*-flashing.rst',
                    'user-guide/flashing/*-prepare.rst',
                    'user-guide/flashing/*note.rst']

# A list of ignored prefixes for module index sorting.
#modindex_common_prefix = []

# Standard epilog to be included in all files.
rst_epilog = '''
.. |docker_tag| replace:: {}
.. |manifest_tag| replace:: {}
'''.format(docker_tag, manifest_tag)

# -- PDF Configuration --------------------------------------------------------

simplepdf_vars = {
        'primary': '#020B3F',
        'secondary': '#000000',
        'cover': '#020B3F',
        'cover-bg': 'white',
        'links': '#2980B9',
        }

simplepdf_file_name = 'FoundriesFactory_' + mp_version + '.pdf'

# -- HTML output config -------------------------------------------------------

# The theme to use for HTML pages
html_theme = 'pydata_sphinx_theme'

# version switcher config
json_url = 'https://docs.foundries.io/latest/_static/switcher.json'
version_match = release
if "dev" in release:
    version_match= 'dev'
    json_url = 'https://raw.githubusercontent.com/foundriesio/docs/refs/heads/next/source/_static/switcher.json'
# Pydata Theme options
html_theme_options = {
    'pygments_light_style': 'default',
    'pygments_dark_style': 'lightbulb',
    'collapse_navigation': 'False',
    'announcement': 'https://raw.githubusercontent.com/foundriesio/docs/refs/heads/main/source/_templates/announcement.html',
    'show_version_warning_banner': True,
    'logo': {
        'alt_text': 'FoundriesFactory',
        'image_light': '_static/logo-light.png',
        'image_dark': '_static/logo-dark.png',
        },
    'logo_link': 'https://www.foundries.io/',
    'collapse_navigation': False,
    'show_nav_level': 0,
    'navbar_start': ['navbar-logo','docsearch',],
    'navbar_center': ['navbar-nav',],
    'navbar_persistent': [],
    'navbar_end': ['version-switcher', 'theme-switcher', 'navbar-icon-links'],
    'secondary_sidebar_items': ['page-toc'],
    'show_prev_next': False, # turn off default theme
    'article_footer_items': ['prev-next'],
    'content_footer_items': [],
    'footer_start':['copyright'],
    'footer_center': ['footer'],
    'footer_end': ['offline-version'],
    'switcher': {
        'json_url': json_url,
        'version_match': version_match,
        },
    'check_switcher': False,
    "header_links_before_dropdown": 4,
    "icon_links": [
        {
            "name": "GitHub",
            "url": "https://github.com/foundriesio/docs",
            "icon": "fa-brands fa-github",
            },
        {
            "name": "LinkedIn",
            "url": "https://www.linkedin.com/company/foundriesio/",
            "icon": "fa-brands fa-linkedin",
            },
        {
            "name": "YouTube",
            "url": "http://youtube.foundries.io/",
            "icon": "fa-brands fa-youtube",
            },
        ],
    "article_header_start": ["breadcrumbs"],
}

# The name of an image file (relative to this directory) to use as a favicon of
# the docs.  This file should be a Windows icon file (.ico) being 16x16 or 32x32
# pixels large.
#html_favicon = None

# Add any paths that contain custom static files (such as style sheets) here,
# relative to this directory. They are copied after the builtin static files,
# so a file named "default.css" will overwrite the builtin "default.css".
html_static_path = ['_static']

# Add custom CSS files.
html_css_files = [
    'css/custom.css'
]

html_js_files = [
    'analytics-events.js',
    'theme-mod.js'
]

# If true, SmartyPants will be used to convert quotes and dashes to
# typographically correct entities.
#html_use_smartypants = True

# Custom sidebar templates, maps document names to template names.
html_sidebars = {
        '**': ['sidebar-nav-bs'],
        # Removes left sidebar from homepage
        'index': [],
        'glossary/index':[],
        }
# If true, links to the reST sources are added to the pages.
html_show_sourcelink = False

# If true, "(C) Copyright ..." is shown in the HTML footer. Default is True.
html_show_copyright = True

#----------------------------Redirects-----------------------------------------

# Maps source: target, target path is relative to source.
redirects = {
     "reference-manual/boards/boards": "../../user-guide/flashing/flashing.html",
     "user-guide/cert-rotation": "rotating-cert.html",
     "reference-manual/docker/compose-apps": "../../user-guide/containers-and-docker/compose-apps.html",
     "reference-manual/docker/configure-docker-helper": "../../user-guide/containers-and-docker/configure-docker-helper.html",
     "reference-manual/docker/containers": "../../user-guide/containers-and-docker/containers.html",
     "user-guide/containers-preloading/container-preloading": "../containers-and-docker/container-preloading.html",
     "user-guide/multi-stage-container/multi-stage-container": "../containers-and-docker/multi-stage-container",
     "reference-manual/factory/team-based-access": "../../user-guide/account-management/team-based-access.html",
     "reference-manual/factory/factory-keys": "../../reference-manual/security/factory-keys.html",
     "reference-manual/factory/container-only-architecture": "factory.html",
     "reference-manual/security/secure-boot": "security.html#secure-boot-hardware-root-of-trust",
     "reference-manual/security/boot-software-updates": "security.html#secure-boot-firmware-updates",
     "reference-manual/security/ota-security": "security.html#secure-over-the-air-updates",
     "reference-manual/security/secure-elements/index": "../security.html#secure-element-as-secrets-storage",
     "reference-manual/troubleshooting/troubleshooting": "../../user-guide/troubleshooting/troubleshooting.html",
     "reference-manual/troubleshooting/troubleshooting#extending-user-groups": "../../user-guide/lmp-customization/lmp-customization.html#extending-user-groups",
     "reference-manual/troubleshooting/troubleshooting#adding-a-new-systemd-startup-service": "../../user-guide/lmp-customization/lmp-customization.html#adding-a-new-systemd-startup-service",
     "reference-manual/troubleshooting/troubleshooting#adding-lmp-users": "../../user-guide/lmp-customization/lmp-customization.html#adding-lmp-users#adding-lmp-users",
     "tutorials/mosquitto": "compose-app/compose-app-mosquitto-broker.html",
     "reference/zephyr": "../index.html",
     "reference/zephyr-branching": "../index.html",
     "user-guide/configure-lmp": "../user-guide/lmp-customization/lmp-customization.html",
     "tutorials/ibm": "../index.html",
     "tutorials/google": "../reference-manual/docker/private-registries.html#configuring-for-ci-google-artifact-registry-gar",
     "tutorials/cloud": "../reference-manual/docker/private-registries.html",
     "tutorials/aws": "../reference-manual/docker/private-registries.html#configuring-ci-for-aws-ecr",
     "tutorial/other-zephyr-boards.html": "../reference-manual/linux/linux-supported.html#ref-linux-supported",
     "tutorial/zephyr-branching": "../tutorials/working-with-tags/working-with-tags.html",
     "reference/vpn": "../reference-manual/remote-access/wireguard.html",
     "reference/secure-element.050.html": "../reference-manual/security/secure-elements/secure-element.050.html",
     "reference/secure-boot": "../reference-manual/security/secure-boot.html",
     "reference/offline-keys": "../reference-manual/security/offline-keys.html",
     "reference/linux": "../reference-manual/linux/linux.html",
     "reference/linux-targets": "../reference-manual/linux/linux-supported.html",
     "reference/linux-repo": "../reference-manual/linux/linux-repo.html",
     "reference/linux-persistent-log": "../reference-manual/linux/linux-persistent-log.html",
     "reference/linux-ota": "../reference-manual/linux/linux-update.html",
     "reference/linux-net-debug": "../reference-manual/linux/linux-net-debug.html",
     "reference/linux-layers": "../reference-manual/linux/linux-layers.html",
     "reference/linux-kernel": "../reference-manual/linux/linux-kernel.html",
     "reference/linux-dev-container": "../user-guide/lmp-customization/linux-building.html",
     "reference-manual/linux/linux-dev-container": "../../user-guide/lmp-customization/linux-building.html",
     "reference/linux-building": "../user-guide/linux/linux-building.html",
     "reference/linux-bt-joiner": "../reference-manual/linux/linux.html",
     "reference/factory-definition": "../reference-manual/factory/factory-definition.html",
     "reference/docker-apps": "../reference-manual/docker/docker.html",
     "reference/device-testing": "../reference-manual/testing/testing.html",
     "reference/device-tags": "../reference-manual/ota/device-tags.html",
     "reference/containers": "../reference-manual/docker/containers.html",
     "reference/container-secrets": "../reference-manual/docker/container-secrets.html",
     "reference/configuration-management": "../reference-manual/ota/fioconfig.html",
     "reference/compose-apps": "../reference-manual/docker/compose-apps.html",
     "reference/app-conversion": "../reference-manual/docker/compose-apps.html",
     "reference/aktualizr-lite": "../reference-manual/ota/aktualizr-lite.html",
     "reference/advanced-tagging": "../reference-manual/ota/advanced-tagging.html",
     "reference-manual/security/secure-boot-imx6ullevk-sec.html": "security.html",
     "reference-manual/security/secure-boot-imx": "security.html",
     "reference-manual/linux/linux-targets": "linux.html",
     "reference-manual/boards/stm32mp1": "../linux/linux-supported.html#id1",
     "reference-manual/security/secure-boot-stm32mp1": "../linux/linux-supported.html#id1",
     "reference-manual/security/boot-software-updates-stm32mp1": "../linux/linux-supported.html#id1",
     "reference-manual/boards/stm32mp15-eval": "../linux/linux-supported.html#id1",
     "reference-manual/boards/stm32mp15-disco": "../linux/linux-supported.html#id1",
     "reference-manual/boards/kv260": "../linux/linux-supported.html#id1",
     "reference-manual/boards/uz3eg-iocc": "../linux/linux-supported.html#id1",
     "reference-manual/boards/versal": "../linux/linux-supported.html#id1",
     "reference-manual/security/secure-boot-zynq": "../linux/linux-supported.html#id1",
     "reference-manual/security/boot-software-updates-zynqmp": "../linux/linux-supported.html#id1",
     "reference-manual/security/tee-on-versal-acap": "../linux/linux-supported.html#id1",
     "howto/zephyr-mcuboot-keys": "../index.html",
     "howto/linux-net-debug": "../reference-manual/linux/linux-net-debug.html",
     "howto/": "index.html",
     "getting-started/create-compose-app": "../tutorials/compose-app/compose-app.html",
     "customer-factory/writing-images": "../getting-started/flash-device/index.html",
     "customer-factory/updating-the-core": "../reference-manual/linux/linux-update.html",
     "customer-factory/source-code": "../tutorials/customizing-the-platform/customizing-the-platform.html",
     "customer-factory/managing": "../getting-started/register-device/index.html",
     "customer-factory/getting-started": "../getting-started/index.html",
     "customer-factory/first-boot": "../getting-started/flash-device/index.html#booting-and-connecting-to-the-network",
     "customer-factory/extending": "../reference-manual/linux/linux-extending.html",
     "customer-factory/docker-apps": "../tutorials/getting-started-with-docker/getting-started-with-docker.html",
     "customer-factory/containers": "../reference-manual/docker/containers.html",
     "customer-factory/configuring": "../index.html",
     "customer-factory/": "index.html",
     "community-factory/using": "../index.html",
     "community-factory/installation": "../index.html",
     "community-factory/docker-apps": "../tutorials/getting-started-with-docker/getting-started-with-docker.html",
     "community-factory/docker-apps-k3s": "../index.html",
     "community-factory/dependencies": "../index.html",
     "community-factory/create-factory": "../getting-started/index.html",
     "community-factory/": "index.html",
     "getting-started/git-config/index": "../install-fioctl/index.html#configuring-git",
     "getting-started/signup/" : "../getting-started/index.html",
     "getting-started/arduino-uno-q/index": "../index.html",
     "getting-started/gs-container-only": "index.html",
     "getting-started/signup-container-only/index": "../signup-lmp/index.html",
     "getting-started/fioup-registration/index": "../index.html",
     "user-guide/flashing/beagleboneblack": "flashing.html",
     "reference-manual/linux/linux-building": "../../user-guide/lmp-customization/linux-building.html",
     "reference-manual/linux/linux-extending": "../../user-guide/lmp-customization/linux-extending.html",
     "reference-manual/qemu/qemu": "../../user-guide/qemu/qemu.html",
     "reference-manual/linux/preloaded-images": "../../user-guide/containers-and-docker/container-preloading.html"
      }

# Enable numref
numfig = True

# -- Single-page link fix -----------------------------------------------------
# Sphinx 9's single-page builders (singlehtml, simplepdf) emit cross-document
# links as "#document-<doc>#<anchor>", which match no ID on the page.
# Several pages can define one anchor ("fioctl"), so each later copy gets an
# extra "<doc>/<anchor>" ID for its own page's links. The original ID stays
# first because simplepdf numbers sections by it.

def fix_single_page_refuris(app, doctree, docname):
    if app.builder.name not in ('singlehtml', 'simplepdf'):
        return
    from docutils import nodes
    from sphinx import addnodes

    owners = {}   # anchor -> [(doc, element)] in page order
    refs = []     # [(reference, doc)]
    stack = [(doctree, docname)]
    while stack:
        node, doc = stack.pop()
        if isinstance(node, addnodes.start_of_file):
            doc = node['docname']
        if isinstance(node, nodes.Element):
            for anchor in node['ids']:
                owners.setdefault(anchor, []).append((doc, node))
            if isinstance(node, nodes.reference):
                refs.append((node, doc))
            stack.extend((child, doc) for child in reversed(node.children))

    unique = {}   # (doc, anchor) -> ID unique on the page
    for anchor, defs in owners.items():
        for doc, node in defs[1:]:
            unique[(doc, anchor)] = doc + '/' + anchor
            node['ids'].append(doc + '/' + anchor)

    for ref, doc in refs:
        refuri = ref.get('refuri', '')
        if refuri.startswith('#document-') and refuri.count('#') > 1:
            target_doc, anchor = refuri[len('#document-'):].split('#', 1)
            ref['refuri'] = '#' + unique.get((target_doc, anchor), anchor)
        elif (doc, ref.get('refid')) in unique:
            # same-page link to a repeated anchor
            ref['refuri'] = '#' + unique[(doc, ref['refid'])]
            del ref['refid']

# PDF :download: links point to the copy published with this release.
def link_pdf_downloads(app, doctree, docname):
    if app.builder.name != 'simplepdf':
        return
    from urllib.parse import quote
    from sphinx import addnodes
    for ref in doctree.findall(addnodes.download_reference):
        if 'filename' in ref and 'refuri' not in ref:
            ref['refuri'] = docs_url + '_downloads/' + quote(ref['filename'])

def configure_pdf_build(app):
    if app.builder.name != 'simplepdf':
        return
    app.add_css_file('css/pdf.css')
    # HTML builders wrap resized images in a link to the full-size file.
    # In the PDF that link leads outside the document, so turn it off (the
    # epub builder does the same).
    app.builder.html_scaled_image_link = False

# llms.txt links to the pages of the release it ships with.
def write_llms_txt(app, exception):
    if exception or app.builder.format != 'html':
        return
    text = app.builder.templates.render(
        'llms.txt', {'docs_url': docs_url, 'release': mp_version})
    with open(os.path.join(app.outdir, 'llms.txt'), 'w') as f:
        f.write(text + '\n')

def setup(app):
    app.connect('build-finished', write_llms_txt)
    app.connect('builder-inited', configure_pdf_build)
    app.connect('doctree-resolved', fix_single_page_refuris)
    app.connect('doctree-resolved', link_pdf_downloads)
