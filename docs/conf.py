import sys
import os
sys.path.insert(0, os.path.abspath('.'))

project = 'AI-DOC 行业观察'
copyright = '2026, armstrongttwalker-alt'
author = 'armstrongttwalker-alt'

extensions = [
    'myst_parser',
    'sphinx_rtd_theme',
    'sphinx_llm.txt',
]

source_suffix = {
    '.rst': 'restructuredtext',
    '.md': 'markdown',
}

master_doc = 'index'

html_theme = 'sphinx_rtd_theme'

html_theme_options = {
    'navigation_depth': 2,
    'collapse_navigation': False,
    'sticky_navigation': True,
}

# sphinx-llm：生成 llms.txt 和每页 Markdown 镜像
llms_txt_enabled = True
llms_txt_full_build = True
llms_txt_description = '技术写作 / 文档工程行业观察，追踪 TC、文档工程、AI × 文档领域最新动态。'

exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

myst_enable_extensions = [
    'colon_fence',
]
