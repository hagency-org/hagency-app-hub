import base64
import json
from pathlib import Path
import tempfile
import unittest

from build_pages import build
from catalog_publish import Refused
from sync_from_octosense import select


class DistributionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.site = self.root/'_site'
        self.bundle = 'artifacts/org.test.app-1.0.0.bundle'
        self.entry = {'manifest': {'name': '<App>', 'id': 'org.test.app', 'version': '1.0.0',
                                   'integrity': {'github': {'repository_id': '100'}}},
                      'artifact': self.bundle, 'status': {'state': 'offered'},
                      'listing': {'icon': 'icon.svg', 'subtitle': 'A & B'}}
        self.write('CNAME', 'apphub.hagency.org\n')
        self.write('templates/pages/index.html', '$cards')
        self.write(self.bundle+'/icon.svg', 'icon')
        self.write(self.bundle+'.pack.json', json.dumps({'schema': 1, 'files': {'icon.svg': 'aWNvbg=='}}))
        data = json.dumps({'sequence': 1, 'published': '2026-01-01', 'entries': [self.entry]})
        self.write('catalog-v2.json', json.dumps({'schema': 2, 'kind': 'github-attested-catalog',
                                                   'catalog': base64.b64encode(data.encode()).decode()}))

    def write(self, relative, value):
        path = self.root/relative
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(value)

    def test_only_files_named_by_the_pack_and_public_metadata(self):
        for path in ['crates/main.rs', 'tools/a.py', 'catalog-candidates/draft/catalog.json',
                     'index/a.json', 'artifacts/old.bundle.pack.json', self.bundle+'/secret']:
            self.write(path, 'private')
        build(self.root, self.site)
        self.assertEqual({str(p.relative_to(self.site)) for p in self.site.rglob('*') if p.is_file()},
                         {'catalog-v2.json', 'index.html', 'CNAME', '.nojekyll',
                          self.bundle+'/icon.svg', self.bundle+'.pack.json'})
        self.assertIn('&lt;App&gt;', (self.site/'index.html').read_text())
        self.assertIn('A &amp; B', (self.site/'index.html').read_text())

    def test_tampered_or_symlinked_artwork_is_rejected(self):
        self.write(self.bundle+'/icon.svg', 'tampered')
        with self.assertRaises(Refused):
            build(self.root, self.site)
        icon = self.root/self.bundle/'icon.svg'
        icon.unlink()
        icon.symlink_to(self.root/'CNAME')
        with self.assertRaises(Refused):
            build(self.root, self.root/'alternate')

    def test_sync_filters_withdrawals_and_requires_github_provenance(self):
        version = 'org.test.app@1.0.0'
        withdrawn = dict(self.entry, status={'state': 'withdrawn'})
        self.assertEqual(list(select([self.entry, withdrawn], [version])), [self.entry])
        with self.assertRaises(Refused):
            list(select([withdrawn], [version]))
        self.entry['manifest']['integrity'] = {}
        with self.assertRaises(Refused):
            list(select([self.entry], [version]))
