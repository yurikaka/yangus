#!/usr/bin/env python3
"""Verify expansion of every glossary variant, including currently unused ones."""
import json
import term_tokens


def expansion_errors(registry):
    errors = []
    for domain, entries in registry.items():
        for source, variants in entries.items():
            for index, value in enumerate(variants):
                try:
                    term_tokens.expand(value, registry)
                except (ValueError, TypeError) as error:
                    errors.append({'domain': domain, 'source': source, 'variant': index, 'error': str(error)})
    return errors


def main():
    registry = term_tokens.load_registry()
    errors = expansion_errors(registry)
    print(json.dumps({'variants': sum(len(v) for entries in registry.values() for v in entries.values()),
                      'errors': errors}, ensure_ascii=False))
    if errors:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
