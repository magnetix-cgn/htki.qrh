#!/usr/bin/env python3
"""Generate and verify both public Rules editions from one maintained source."""

import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urljoin

CANONICAL = 'https://htki.de/rules/'
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
        'meta', 'param', 'source', 'track', 'wbr'}
BLOCK_TYPES = {'section': 'section', 'div': 'group', 'article': 'article',
               'ul': 'list', 'ol': 'list', 'li': 'list_item', 'table': 'table',
               'thead': 'table_head', 'tbody': 'table_body', 'tr': 'table_row',
               'th': 'table_header', 'td': 'table_cell'}
INLINE = {'a', 'code', 'strong', 'em', 'span', 'br'}


class Node:
    def __init__(self, tag, attrs=()):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children = []

    def descendants(self, tag):
        for child in self.children:
            if isinstance(child, Node):
                if child.tag == tag:
                    yield child
                yield from child.descendants(tag)


class Document(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.root = Node('document')
        self.stack = [self.root]
        self.feed(source)
        self.close()
        if len(self.stack) != 1:
            raise ValueError('Unclosed HTML element')

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.stack[-1].tag != tag:
            raise ValueError(f'Unbalanced HTML: {tag}')
        self.stack.pop()

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def raw_text(node):
    if isinstance(node, str):
        return node
    if node.tag == 'br':
        return '\n'
    return ''.join(raw_text(child) for child in node.children)


def prose(node):
    return re.sub(r'[\t\n\r\f ]+', ' ', raw_text(node)).strip()


def semantic(node):
    """Keep authored language boundaries, wording, ordering and useful markup."""
    result = {}
    for key in ('id', 'lang'):
        if key in node.attrs:
            result['language' if key == 'lang' else key] = node.attrs[key]
    if re.fullmatch(r'h[1-6]', node.tag):
        result.update(type='heading', level=int(node.tag[1]))
    elif node.tag in ('p', 'caption', 'th', 'td') or (node.tag == 'li' and
            all(isinstance(child, str) or child.tag in INLINE for child in node.children)):
        result['type'] = {'p': 'paragraph', 'caption': 'table_caption',
                          'th': 'table_header', 'td': 'table_cell', 'li': 'list_item'}[node.tag]
        if 'scope' in node.attrs:
            result['scope'] = node.attrs['scope']
    elif node.tag == 'pre':
        result.update(type='code_block', text=raw_text(node))
        return result
    elif node.tag in BLOCK_TYPES:
        result['type'] = BLOCK_TYPES[node.tag]
        if node.tag in ('ol', 'ul'):
            result['ordered'] = node.tag == 'ol'
        if node.tag == 'th' and 'scope' in node.attrs:
            result['scope'] = node.attrs['scope']
        result['content'] = []
        for child in node.children:
            if isinstance(child, str):
                if child.strip():
                    raise ValueError(f'Unwrapped content in {node.tag}')
            else:
                result['content'].append(semantic(child))
        return result
    else:
        raise ValueError(f'Unsupported content element: {node.tag}')
    unexpected = [child.tag for child in descendants_any(node) if child.tag not in INLINE]
    if unexpected:
        raise ValueError(f'Unsupported inline content: {unexpected}')
    result['text'] = prose(node)
    links = [{'text': prose(link), 'url': urljoin(CANONICAL, link.attrs['href'])}
             for link in node.descendants('a')]
    if links:
        result['links'] = links
    codes = [raw_text(code) for code in node.descendants('code')]
    if codes:
        result['inline_code'] = codes
    return result


def descendants_any(node):
    for child in node.children:
        if isinstance(child, Node):
            yield child
            yield from descendants_any(child)


def generate(root):
    source = (root / 'scripts/rules/source.html').read_text(encoding='utf-8')
    document = Document(source).root
    ids = [node.attrs['id'] for node in descendants_any(document) if 'id' in node.attrs]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate document identifiers')
    versions = re.findall(r'Version ([0-9]+\.[0-9]+) · ([^<]+)', source)
    if len(versions) != 1:
        raise ValueError('Expected exactly one visible Rules version/date')
    version, modified = versions[0]
    canonical = [node.attrs.get('href') for node in document.descendants('link')
                 if node.attrs.get('rel') == 'canonical']
    if canonical != [CANONICAL]:
        raise ValueError('Unexpected canonical source')
    main, = document.descendants('main')
    sections = []
    for node in main.children:
        if isinstance(node, str) and not node.strip():
            continue
        if not isinstance(node, Node) or node.tag != 'section' or not node.attrs.get('id'):
            raise ValueError('All main content must be in identified sections')
        section = semantic(node)
        section['source_url'] = CANONICAL + '#' + section['id']
        # These are the source's change-history entries, not superseding rules.
        section['type'] = 'revision' if section['id'].startswith('revision-') else 'section'
        sections.append(section)
    if not sections or 'revision-' + version.replace('.', '-') not in ids:
        raise ValueError('Missing current version history')
    for language in ('de', 'en'):
        section, = [node for node in main.descendants('section')
                    if node.attrs.get('id') == language]
        for rule in section.descendants('li'):
            if not rule.attrs.get('id'):
                raise ValueError('Numbered rules require stable identifiers')
    source_hash = hashlib.sha256(source.encode('utf-8')).hexdigest()
    metadata = {'schema_version': '1.0', 'rules_version': version,
                'modified': modified, 'canonical_source': CANONICAL,
                'json_url': CANONICAL + 'rules.json', 'source_sha256': source_hash,
                'domain_whitelist_url': CANONICAL + 'domain-whitelist.json',
                'sections': sections}
    head_marker = '</head>'
    if source.count(head_marker) != 1:
        raise ValueError('Expected one HTML head')
    header = ('<meta name="htki-rules-version" content="' + version + '">'
              '<meta name="htki-rules-source-sha256" content="' + source_hash + '">')
    html = '<!-- Generated by scripts/rules/generate.py; edit scripts/rules/source.html. -->\n'
    html += source.replace(head_marker, header + head_marker)
    return {'rules/index.html': html.encode('utf-8'),
            'rules/rules.json': (json.dumps(metadata, ensure_ascii=False, indent=2) + '\n').encode('utf-8')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Reject missing or stale outputs')
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    outputs = generate(args.root)
    stale = []
    for name, data in outputs.items():
        path = args.root / name
        if args.check:
            if not path.is_file() or path.read_bytes() != data:
                stale.append(name)
        else:
            path.write_bytes(data)
    if stale:
        parser.exit(1, 'Stale Rules outputs: ' + ', '.join(stale) + '; regenerate both editions.\n')
    print('Rules HTML and JSON: ' + ('consistent' if args.check else 'generated'))


if __name__ == '__main__':
    main()
