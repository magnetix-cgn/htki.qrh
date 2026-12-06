"""Check complete content preservation and stale-output release failures."""

import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('rules_generator', ROOT / 'scripts/rules/generate.py')
GENERATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GENERATOR)


def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.get('content', []):
            yield from walk(child)


def compact(text):
    return re.sub(r'[\t\n\r\f ]+', '', text)


class RulesTests(unittest.TestCase):
    def test_complete_ordered_text_links_code_and_languages(self):
        source = (ROOT / 'scripts/rules/source.html').read_text(encoding='utf-8')
        dom = GENERATOR.Document(source).root
        main, = dom.descendants('main')
        output = GENERATOR.generate(ROOT)
        data = json.loads(output['rules/rules.json'])
        nodes = [node for section in data['sections'] for node in walk(section)]
        self.assertEqual(compact(GENERATOR.raw_text(main)),
                         compact(''.join(node.get('text', '') for node in nodes)))
        self.assertEqual([{'text': GENERATOR.prose(a),
                           'url': urljoin(GENERATOR.CANONICAL, a.attrs['href'])}
                          for a in main.descendants('a')],
                         [link for node in nodes for link in node.get('links', [])])
        self.assertEqual([GENERATOR.raw_text(pre) for pre in main.descendants('pre')],
                         [node['text'] for node in nodes if node['type'] == 'code_block'])
        self.assertEqual([node.attrs['lang'] for node in GENERATOR.descendants_any(main)
                          if 'lang' in node.attrs],
                         [node['language'] for node in nodes if 'language' in node])
        self.assertEqual([node.attrs['id'] for node in GENERATOR.descendants_any(main)
                          if 'id' in node.attrs],
                         [node['id'] for node in nodes if 'id' in node])
        self.assertIn('content="' + data['source_sha256'] + '"', output['rules/index.html'].decode())
        self.assertIn('Version ' + data['rules_version'] + ' ·', output['rules/index.html'].decode())

    def test_checked_in_editions_match(self):
        for path, data in GENERATOR.generate(ROOT).items():
            self.assertEqual((ROOT / path).read_bytes(), data, path)

    def test_release_check_rejects_each_stale_edition_and_source_change(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'scripts/rules').mkdir(parents=True)
            (root / 'rules').mkdir()
            source = (ROOT / 'scripts/rules/source.html').read_bytes()
            (root / 'scripts/rules/source.html').write_bytes(source)
            expected = GENERATOR.generate(root)
            def check():
                return subprocess.run([sys.executable, str(ROOT / 'scripts/rules/generate.py'),
                                       '--root', str(root), '--check'], capture_output=True).returncode
            for name, data in expected.items():
                (root / name).write_bytes(data)
            self.assertEqual(check(), 0)
            for name, data in expected.items():
                (root / name).write_bytes(data + b' ')
                self.assertNotEqual(check(), 0)
                (root / name).write_bytes(data)
            changed = source.replace(b'Rules before execution', b'Rules before every execution')
            self.assertNotEqual(changed, source)
            (root / 'scripts/rules/source.html').write_bytes(changed)
            self.assertNotEqual(check(), 0)

    def test_unknown_content_fails_instead_of_silently_disappearing(self):
        with self.assertRaises(ValueError):
            GENERATOR.semantic(GENERATOR.Node('unknown'))


if __name__ == '__main__':
    unittest.main()
