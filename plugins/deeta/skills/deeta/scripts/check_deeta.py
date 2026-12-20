"""Check .deeta merge files against the JSON Schema and the "Structural rules" in
references/deeta-import-v1.md.

Usage: python3 scripts/check_deeta.py FILE [FILE ...]

The schema check needs the jsonschema package (pip install jsonschema). Without it,
or without the schema file, the structural rules are still checked and the schema
check is reported as skipped. The schema is found next to this script, in
../references/, or in ./references/. This is not Deeta's own validator; section 11
of the reference lists where the two differ.

Exit codes: 0 every file passed both checks; 1 a file failed; 2 no file given;
3 no file failed, but the schema check was skipped.
"""
import json
import os
import re
import sys

try:
    import jsonschema
except ImportError:
    jsonschema = None

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATHS = [
    os.path.join(HERE, 'deeta-import-v1.schema.json'),
    os.path.join(HERE, '..', 'references', 'deeta-import-v1.schema.json'),
    os.path.join('references', 'deeta-import-v1.schema.json'),
]
NEW = re.compile(r'^new(:[A-Za-z0-9_-]{1,64})?$')
CORE_FIELDS = ['phoneNumbers', 'emailAddresses', 'urlAddresses', 'physicalAddresses']
MAX_DEPTH = 7
LIST_SECTIONS = ['contacts', 'deets', 'relationships', 'tags', 'groups', 'self_deets', 'deet_sets']
MAP_SECTIONS = ['contact_tag_ids', 'group_members']
EXIT_SKIPPED = 3


def load_validator():
    if jsonschema is None:
        return None
    path = next((p for p in SCHEMA_PATHS if os.path.exists(p)), None)
    if path is None:
        return None
    with open(path) as f:
        return jsonschema.Draft202012Validator(json.load(f))


def rows(d, section):
    """The section's rows that are objects; anything else is reported by shape_errors."""
    value = d.get(section)
    return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []


def mapping(d, section):
    value = d.get(section)
    return value if isinstance(value, dict) else {}


def listed(value):
    return value if isinstance(value, list) else []


def shape_errors(d):
    """Sections whose shape the structural rules can't read."""
    errs = []
    for section in LIST_SECTIONS:
        value = d.get(section)
        if value is None:
            continue
        if not isinstance(value, list):
            errs.append(f"{section}: must be a list, found {type(value).__name__}")
            continue
        for i, x in enumerate(value):
            if not isinstance(x, dict):
                errs.append(f"{section}[{i}]: must be an object, found {type(x).__name__}")
    for section in MAP_SECTIONS:
        value = d.get(section)
        if value is None:
            continue
        if not isinstance(value, dict):
            errs.append(f"{section}: must be an object, found {type(value).__name__}")
            continue
        for key, ids in value.items():
            if not isinstance(ids, list):
                errs.append(f"{section} {key}: must be a list, found {type(ids).__name__}")
    return errs


def duplicates(values):
    seen, dup = set(), set()
    for v in values:
        if v in seen:
            dup.add(v)
        seen.add(v)
    return sorted(dup, key=str)


def parent_chain_errors(section, items, owner, field='parentDeetId'):
    """Rule 5 for one section: parent in the same section and owner, no loop, depth <= 7."""
    errs = []
    by_id = {x.get('id'): x for x in items}
    for x in items:
        parent, depth, seen = x.get(field), 1, {x.get('id')}
        while parent:
            if parent not in by_id:
                errs.append(f"{section} {x.get('id')}: parent {parent} is not a row in {section}")
                break
            if parent in seen:
                errs.append(f"{section} {x.get('id')}: parent chain loops")
                break
            if owner(by_id[parent]) != owner(x):
                errs.append(f"{section} {x.get('id')}: parent {parent} belongs to a different person or relationship")
                break
            seen.add(parent)
            depth += 1
            parent = by_id[parent].get(field)
        if depth > MAX_DEPTH:
            errs.append(f"{section} {x.get('id')}: nested {depth} deep, more than {MAX_DEPTH}")
    return errs


def structural(d):
    errs = []
    people = rows(d, 'contacts')
    rels = rows(d, 'relationships')
    deets = rows(d, 'deets')
    tags = rows(d, 'tags')
    groups = rows(d, 'groups')
    self_deets = rows(d, 'self_deets')
    deet_sets = rows(d, 'deet_sets')

    person_ids = [p.get('id') for p in people]
    mode = {p.get('id'): p.get('importType') for p in people}

    # Rule 1 (people half) and rule 2.
    for key in duplicates([i for i in person_ids if isinstance(i, str) and i.startswith('new:')]):
        errs.append(f"contacts: {key} is declared more than once")
    for key in duplicates([i for i in person_ids if isinstance(i, str) and not NEW.match(i)]):
        errs.append(f"contacts: existing person {key} has more than one row")

    # Rule 4: row ids unique per section; relationship ids unique.
    for section, items in [('deets', deets), ('tags', tags), ('groups', groups),
                           ('self_deets', self_deets), ('deet_sets', deet_sets)]:
        for key in duplicates([x.get('id') for x in items]):
            errs.append(f"{section}: row id {key} appears more than once")
    for key in duplicates([r.get('id') for r in rels if r.get('id') != 'new']):
        errs.append(f"relationships: id {key} appears more than once")

    rel_ids = {r.get('id') for r in rels}
    tag_ids = {t.get('id') for t in tags}
    group_ids = {g.get('id') for g in groups}
    self_deet_ids = {x.get('id') for x in self_deets}

    # Rule 3: one owner per deet, and it exists in this file.
    for x in deets:
        contact, rel = x.get('contactId'), x.get('relationshipId')
        if bool(contact) == bool(rel):
            errs.append(f"deets {x.get('id')}: needs exactly one of contactId and relationshipId")
        if contact and contact not in mode:
            errs.append(f"deets {x.get('id')}: contactId {contact} has no row in contacts")
        if rel and rel not in rel_ids:
            errs.append(f"deets {x.get('id')}: relationshipId {rel} has no row in relationships")

    # Rule 5.
    errs += parent_chain_errors('deets', deets, lambda x: (x.get('contactId'), x.get('relationshipId')))
    errs += parent_chain_errors('self_deets', self_deets, lambda x: None)
    errs += parent_chain_errors('groups', groups, lambda x: None, 'parentGroupId')

    # Rule 1: every other reference names a row of the right section.
    for s in deet_sets:
        for member in listed(s.get('memberSelfDeetIds')):
            if member not in self_deet_ids:
                errs.append(f"deet_sets {s.get('id')}: member {member} is not a row in self_deets")
    for r in rels:
        for end in (r.get('fromContactId'), r.get('toContactId')):
            if isinstance(end, str) and end.startswith('new:') and end not in mode:
                errs.append(f"relationships {r.get('id')}: {end} is not declared in contacts")

    # Rules 1 and 7: tag and group membership.
    for pid, tag_list in mapping(d, 'contact_tag_ids').items():
        if pid not in mode:
            errs.append(f"contact_tag_ids: {pid} has no row in contacts")
        elif mode[pid] == 'update':
            errs.append(f"contact_tag_ids: {pid} says update, so it can't be tagged in this file")
        for tag in listed(tag_list):
            if tag not in tag_ids:
                errs.append(f"contact_tag_ids: tag {tag} is not a row in tags")
    for gid, members in mapping(d, 'group_members').items():
        if gid not in group_ids:
            errs.append(f"group_members: group {gid} is not a row in groups")
        for pid in listed(members):
            if pid not in mode:
                errs.append(f"group_members: {pid} has no row in contacts")
            elif mode[pid] == 'update':
                errs.append(f"group_members: {pid} says update, so it can't join a group in this file")

    # Rule 6: one entry per field and label unless every entry under it has an id;
    # an id at most once in a field.
    for p in people:
        for field in CORE_FIELDS:
            entries = [e for e in listed(p.get(field)) if isinstance(e, dict)]
            by_label = {}
            for e in entries:
                by_label.setdefault(str(e.get('label', '')).lower(), []).append(e)
            for label, group in by_label.items():
                if len(group) > 1 and not all('id' in e for e in group):
                    errs.append(f"contacts {p.get('id')}: {field} has more than one '{label}' entry without an id on each")
            for key in duplicates([e['id'] for e in entries if 'id' in e]):
                errs.append(f"contacts {p.get('id')}: {field} id {key} appears more than once")

    # Rule 8.
    if self_deets and not d.get('self_profile'):
        errs.append('self_deets need a self_profile row')

    # Rule 10.
    if not (people or rels or d.get('self_profile')):
        errs.append('the file changes nothing: it needs a person, relationship or self_profile row')

    # Rule 11.
    for r in rels:
        if NEW.match(str(r.get('id', ''))) and r.get('fromContactId') == r.get('toContactId'):
            errs.append(f"relationships {r.get('id')}: a new relationship needs two different people")

    return errs


def check(path, validator):
    with open(path) as f:
        d = json.load(f)
    schema_errs = None
    if validator is not None:
        schema_errs = [
            f"{'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message[:160]}"
            for e in validator.iter_errors(d)
        ]
    if not isinstance(d, dict):
        return schema_errs, [f"the file must be a JSON object, found {type(d).__name__}"]
    struct_errs = shape_errors(d)
    try:
        struct_errs += structural(d)
    except Exception as e:  # a row shaped in a way the rules can't read
        struct_errs.append(f"structural check stopped on a badly shaped row ({type(e).__name__}: {e})")
    return schema_errs, struct_errs


def main(paths):
    if not paths:
        print(__doc__)
        return 2
    validator = load_validator()
    if validator is None:
        reason = 'jsonschema is not installed' if jsonschema is None else 'the schema file was not found'
        print(f'Schema check skipped: {reason}. Structural rules are still checked, '
              f'but a file is not checked until the schema check runs too. '
              f'Run pip install jsonschema (add --break-system-packages if pip refuses) '
              f'and run this again.')
    failed = 0
    for path in paths:
        try:
            schema_errs, struct_errs = check(path, validator)
        except (OSError, ValueError) as e:
            print(f'{path}: could not read as JSON ({e})')
            failed += 1
            continue
        schema = 'skipped' if schema_errs is None else ('OK' if not schema_errs else 'FAIL')
        structure = 'OK' if not struct_errs else 'FAIL'
        print(f'{path}: schema {schema} | structure {structure}')
        for e in (schema_errs or [])[:10]:
            print('   schema:', e)
        for e in struct_errs:
            print('   structure:', e)
        failed += bool(schema_errs or struct_errs)
    if failed:
        return 1
    return EXIT_SKIPPED if validator is None else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
