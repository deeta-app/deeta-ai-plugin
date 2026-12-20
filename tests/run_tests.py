"""Run scripts/check_deeta.py on every file in tests/cases/ and on the three
examples in references/, and compare each exit code with the expected one.

Usage: python3 tests/run_tests.py [SKILL_FOLDER]

SKILL_FOLDER holds scripts/ and references/. Without it, the folder above
tests/ is used.

Every file is checked twice: once with jsonschema, and once with it hidden
(sys.modules["jsonschema"] = None), when only the structural rules run.

Exit codes: 0 every result matched; 1 a result didn't match; 3 jsonschema is not
installed, so only the run without it took place.
"""
import contextlib
import importlib.util
import io
import os
import sys

CASES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cases')
SKILL = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(CASES))
CHECKER = os.path.join(SKILL, 'scripts', 'check_deeta.py')

# name: (exit code with jsonschema, exit code without it).
VALID = (0, 3)
SCHEMA = (1, 3)
STRUCTURE = (1, 1)
EXPECTED = {
    'references/example-minimal.json': VALID,
    'references/example-enrich.json': VALID,
    'references/example-relationships.json': VALID,
    'valid-update-and-new-person': VALID,
    'valid-additive-child-deet': VALID,
    'valid-format-version-1-9': VALID,
    'valid-inferred-relationship': VALID,
    'schema-null-organization': SCHEMA,
    'schema-import-type-on-new-row': SCHEMA,
    'schema-existing-id-without-import-type': SCHEMA,
    'schema-invented-field': SCHEMA,
    'schema-invented-person-id': SCHEMA,
    'schema-deet-value-281-chars': SCHEMA,
    'rule01-undeclared-new-key': STRUCTURE,
    'rule01-new-key-declared-twice': STRUCTURE,
    'rule02-existing-person-twice': STRUCTURE,
    'rule03-deet-owner-only-in-export': STRUCTURE,
    'rule03-relationship-not-in-file': STRUCTURE,
    'rule04-tag-id-twice': STRUCTURE,
    'rule05-deet-parent-loop': STRUCTURE,
    'rule05-deet-nested-8-deep': STRUCTURE,
    'rule05-group-parent-loop': STRUCTURE,
    'rule05-group-nested-8-deep': STRUCTURE,
    'rule05-group-parent-missing': STRUCTURE,
    'rule06-label-twice-without-ids': STRUCTURE,
    'rule07-update-person-tagged': STRUCTURE,
    'rule07-update-person-in-group': STRUCTURE,
    'rule08-self-deets-without-profile': STRUCTURE,
    'rule10-changes-nothing': STRUCTURE,
    'rule11-new-relationship-with-yourself': STRUCTURE,
    'shape-contact-tag-ids-is-a-list': STRUCTURE,
    'shape-deets-is-a-string': STRUCTURE,
    'shape-group-members-not-a-list': STRUCTURE,
    'shape-top-level-array': STRUCTURE,
    'shape-not-json': STRUCTURE,
}


def load_checker(name, hide_jsonschema):
    """Imports check_deeta.py as a new module, with jsonschema hidden if asked."""
    saved = sys.modules.get('jsonschema', False)
    if hide_jsonschema:
        sys.modules['jsonschema'] = None
    try:
        spec = importlib.util.spec_from_file_location(name, CHECKER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        if hide_jsonschema:
            if saved is False:
                del sys.modules['jsonschema']
            else:
                sys.modules['jsonschema'] = saved


def path_of(name):
    if name.startswith('references/'):
        return os.path.join(SKILL, name)
    return os.path.join(CASES, name + '.deeta')


def run(checker, path):
    """The checker's exit code and output for one file."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            code = checker.main([path])
        except Exception as e:
            print(f'crashed: {type(e).__name__}: {e}')
            code = 'crash'
    return code, out.getvalue()


def main():
    case_files = sorted(f[:-len('.deeta')] for f in os.listdir(CASES) if f.endswith('.deeta'))
    listed = sorted(n for n in EXPECTED if not n.startswith('references/'))
    if case_files != listed:
        print('tests/cases/ and EXPECTED differ:')
        print('  no expected result:', sorted(set(case_files) - set(listed)))
        print('  no file:', sorted(set(listed) - set(case_files)))
        return 1

    have_jsonschema = importlib.util.find_spec('jsonschema') is not None
    runs = [('without jsonschema', 1, load_checker('check_deeta_without', True))]
    if have_jsonschema:
        runs.insert(0, ('with jsonschema', 0, load_checker('check_deeta_with', False)))

    failures = 0
    for label, column, checker in runs:
        for name, expected in EXPECTED.items():
            code, output = run(checker, path_of(name))
            if code != expected[column]:
                failures += 1
                print(f'FAIL {label}: {name} exited {code}, expected {expected[column]}')
                print('    ' + output.strip().replace('\n', '\n    '))
        print(f'{label}: {len(EXPECTED)} files checked')

    if failures:
        print(f'{failures} result(s) did not match.')
        return 1
    if not have_jsonschema:
        print('jsonschema is not installed, so the run with it was skipped. '
              'Run pip install jsonschema (add --break-system-packages if pip refuses) '
              'and run this again.')
        return 3
    print('All results matched.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
