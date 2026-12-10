import os
import sys

# Project information
project = 'ROSCon India Video Archive'
copyright = '2026, ROSCon India'
author = 'ROSCon India'
release = '1.0'

extensions = []

templates_path = ['_templates']
exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

html_theme = 'sphinx_rtd_theme'

html_static_path = ['_static']

html_title = 'ROSCon India Video Archive'

html_css_files = [
    'css/custom.css',
]

html_js_files = [
    'js/archive.js',
]
