#!/usr/bin/env python3
"""Check that the glossary scope exercise adds no new term identities.

The fixture contains identities only, not translations, and permits removals and
restoration of terms present before this exercise. It does not classify whether
a retained identity is actually a proper name.
"""
import json
from pathlib import Path
import term_tokens

ROOT = Path(__file__).resolve().parent.parent
BASELINE = ROOT / 'tests/fixtures/glossary_scope_baseline.json'


def added_terms(baseline, registry):
    if set(baseline['domains']) != {'internal', 'atlas'} or set(registry) != {'internal', 'atlas'}:
        raise ValueError('baseline and registry must contain exactly internal and atlas domains')
    result = {}
    for domain in ('internal', 'atlas'):
        sources = baseline['domains'][domain]['sources']
        if (not isinstance(sources, list) or any(not isinstance(s, str) or not s for s in sources)
                or len(sources) != len(set(sources))):
            raise ValueError(f'invalid baseline sources for {domain}')
        result[domain] = sorted(set(registry[domain]) - set(sources))
    return result


def glossary_sources(path):
    """Read all identities, including entries with no translation variants."""
    entries = json.loads(Path(path).read_text(encoding='utf-8'))['entries']
    if not isinstance(entries, list):
        raise ValueError('glossary entries must be a list')
    sources = []
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get('source'), str) or not entry['source']:
            raise ValueError('invalid glossary source')
        sources.append(entry['source'])
    if len(sources) != len(set(sources)):
        raise ValueError('duplicate glossary source')
    return sources


def current_sources():
    return {'internal': glossary_sources(term_tokens.INTERNAL), 'atlas': glossary_sources(term_tokens.ATLAS)}

def main():
    baseline = json.loads(BASELINE.read_text(encoding='utf-8'))
    result = added_terms(baseline, current_sources())
    print(json.dumps({'baseline_commit': baseline['baseline_commit'], 'added': result}, ensure_ascii=False))
    if any(result.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
