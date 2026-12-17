import sys
import os
sys.path.insert(0, os.path.abspath('.'))

project = 'AI-DOC 行业观察'
copyright = '2026, armstrongttwalker-alt'
author = 'armstrongttwalker-alt'

extensions = [
    'myst_parser',
]

source_suffix = {
    '.rst': 'restructuredtext',
    '.md': 'markdown',
}

master_doc = 'index'

html_theme = 'sphinx_rtd_theme'

exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

myst_enable_extensions = [
    'colon_fence',
]
