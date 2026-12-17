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

# sphinx-llm（NVIDIA）：生成 llms.txt 和每页 Markdown 镜像
llms_txt_full_build = True       # 同时生成 llms-full.txt（完整内容版）
llms_txt_nested_enabled = True   # 每个子目录生成独立的 llms.txt

exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

html_static_path = ['_static']
html_css_files = ['custom.css']

myst_enable_extensions = [
    'colon_fence',
]
