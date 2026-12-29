#!/usr/bin/env python3
"""Build a static distribution from the release tree. Never traverse candidates."""
import base64
import html
import json
from pathlib import Path
import re
import shutil
from string import Template
from urllib.parse import quote

from catalog_publish import regular_file, require, safe_path

CHINESE = {
    'io.github.ymote.githubnotes': '编写 Markdown 笔记，确认后保存到 GitHub。',
    'io.github.ymote.googlecalendar': '起草日程，在同步前检查活动详情。',
    'io.github.ymote.inboxassistant': '整理 Gmail 邮件，预览回复和重要提醒。',
    'org.ymote.reporadar': '关注开源项目，追踪最新版本。',
    'io.github.ymote.skypulse': '搜索城市，查看逐小时天气和未来七天预报。',
    'io.github.ymote.wanderatlas': '规划每日行程，核对行李清单并换算外币。',
    'io.github.ymote.auraflow': '离线记录饮水和心情，跟随节奏练习呼吸。',
    'io.github.ymote.parislumiere': '探索巴黎街区和步行路线，查阅实用法语短句。',
}


def build(root, site):
    # Require a fresh output directory so obsolete files can never be deployed.
    site.mkdir()
    (site/'.nojekyll').touch()

    def copy(relative):
        src = regular_file(root, relative)
        dst = site/relative
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        return dst

    require(copy('CNAME').read_text().strip() == 'apphub.hagency.org', 'Unexpected Pages domain')
    if (root/'catalog.json').exists():
        copy('catalog.json')
    envelope = json.loads(copy('catalog-v2.json').read_bytes())
    require(envelope['schema'] == 2 and envelope['kind'] == 'github-attested-catalog', 'Expected v2 catalog')
    catalog = json.loads(base64.b64decode(envelope['catalog'], validate=True))
    apps = {}
    for entry in catalog['entries']:
        if entry['status']['state'] != 'offered':
            continue
        manifest = entry['manifest']
        name = manifest['id'] + '-' + manifest['version']
        bundle = 'artifacts/' + name + '.bundle'
        require(re.fullmatch('[a-zA-Z0-9.+-]+', name) and entry['artifact'] == bundle, 'Invalid bundle path')
        pack = json.loads(copy(bundle + '.pack.json').read_bytes())
        # Only files represented by the pack are public, even if a checkout
        # contains extra unreviewed files alongside them.
        for file, encoded in pack['files'].items():
            safe_path(file)
            dst = copy(bundle + '/' + file)
            require(dst.read_bytes() == base64.b64decode(encoded, validate=True), 'Pack and bundle differ')
        apps[manifest['id']] = entry
    cards = []
    for app_id, entry in apps.items():
        listing, manifest = entry['listing'], entry['manifest']
        icon = listing.get('icon')
        image = ''
        if icon:
            path = entry['artifact'] + '/' + str(safe_path(icon))
            regular_file(site, path)
            image = f'<img src="{quote(path)}" width="52" height="52" alt="">'
        cards.append(f'''<article>{image}<div><h3>{html.escape(manifest['name'])}</h3>
            <small>v{html.escape(manifest['version'])}</small>
            <p>{html.escape(listing['subtitle'])}</p>
            <p lang="zh-CN">{html.escape(CHINESE.get(app_id, ''))}</p></div></article>''')
    template = Template(regular_file(root, 'templates/pages/index.html').read_text())
    (site/'index.html').write_text(template.substitute(
        cards='\n'.join(cards), count=len(cards), sequence=int(catalog['sequence']),
        published=html.escape(catalog['published'])))


if __name__ == '__main__':
    build(Path.cwd(), Path('_site'))
