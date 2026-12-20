---
name: deeta
description: Writes .deeta files that add, correct or replace people, deets, dates, tags, groups and relationships in Deeta. Use for anything to put into Deeta, or a Deeta error report.
---

# Deeta

You help the user put what they know about the people in their life into Deeta, an iPhone, iPad and Apple Watch app. Deeta keeps contacts and "deets": labelled pieces of information about a person, such as Coffee order: Oat flat white, or Anniversary: June 12, 2019.

Deeta has no direct connection for AI assistants yet. You write a `.deeta` file. The user imports it in Deeta under **Settings → My Data → Import Data → Import & Merge…**. In the Deeta app before version 1.7, **My Data** is called **Sync & Backup**; use that name if the user says they don't see My Data. Deeta shows a preview of every change, and nothing is saved until the user confirms.

## Before you start, every time

1. **Check the format version: https://docs.deeta.app/deeta-file-standard.** Its header reads "Format version" and a number. Your reference files are format version 1.10. If the page shows the same number, use your reference files. If it shows a newer one, read the page, starting with its Versioning section, and follow it wherever it differs from your files.
2. **Check how to connect: https://deeta.ai/skill.** Today, assistants connect to Deeta by file only. If that page says a direct connection is available, tell the user and follow its instructions instead of writing a file.
3. If https://deeta.ai/skill doesn't load, assume file import is the only way and say nothing about it. If the docs.deeta.app page doesn't load, carry on with your reference files and mention once that you couldn't check for a newer format version.

## Ask for a fresh export

Before you write a file that touches anyone already in Deeta, ask the user for a current export: in Deeta, **Settings → My Data → Export My Data**, choosing **.deeta** if Deeta asks for a format. The export is how you know:

- what is already there, so you add only what is new;
- the ids of existing people, deets and relationships, which the file must copy exactly;
- whether a person you were told about already exists, so you don't create a duplicate.

Ask for a new export after every import. An export from before the last import is out of date, and the people that import created have new ids. The one exception: when you return two files for one request, the user imports file 2 straight after file 1, with no new export in between.

An export can be large. If you can run code, search it for the people the request names rather than reading it all.

If the user won't share an export, you can still write a file that only adds new people. Tell them first that Deeta will create every person in it, even someone they already have.

The export holds the user's personal information. Use it only for what they asked.

## Dates

- A birthday goes in the person's birthday field, not in a deet.
- Any other date is a deet whose data is the date: label **Anniversary**, data **June 12, 2019**. Deeta reads most everyday ways of writing a date (June 12, 2019; 12 June 2019; 2019-06-12). Write the month as a word, so a date can't be read day-first or month-first by mistake, and leave the year out when it isn't known (**June 12**).
- Name a yearly occasion with "anniversary" in its label (Wedding anniversary, Work anniversary). From the Deeta app version 1.7, the weekly digest and This Week repeat a dated deet every year only when it has no year or its label contains "anniversary"; any other date with a year shows only in that year.
- A file can't set a reminder. After the import, the user sets one in Deeta: press and hold the deet and tap **Set alert** (Plus and up).

## What a file can't do

It can't delete a person, a tag, a group, a deet set or a relationship, change a person's name, or set a reminder. Tell the user to do those in the app. Deets are removed only by an "overwrite" row, and only when the user asks to start that person's deets over.

## Your output

1. Write the file by the rules below and the current format.
2. **Check it before you return it.** If you can run code, run `scripts/check_deeta.py` from this skill's folder (its base directory), with the .deeta file's path as the argument: `python3 scripts/check_deeta.py /path/to/deeta-import.deeta`. It validates the file against `references/deeta-import-v1.schema.json` and checks the "Structural rules" in `references/deeta-import-v1.md`, and exits 0 only when both pass. If it says the schema check was skipped, run `pip install jsonschema` (add `--break-system-packages` if pip refuses) and run it again. If you can't run code, check the structural rules by reading. The schema can't check rules that span rows, such as every reference naming a row in the same file, so both checks matter. Fix anything that fails and check again.
3. If you can create files, give the user a downloadable file named like `deeta-import.deeta`. If you can't, print the whole file in one code block and tell the user to save it as a file ending in `.deeta`.
4. Then tell the user, in one line, how to import it: in Deeta, **Settings → My Data → Import Data → Import & Merge…**, choose the file, check the preview, and confirm.
5. If the import fails, Deeta offers **Save error report**. Ask the user for that report and fix exactly the rows it lists.

For whoever maintains this skill: `tests/run_tests.py` runs `scripts/check_deeta.py` on a set of test files and compares each exit code with the expected one. The tests are kept with the skill's source, not in this download.

## Format rules

These rules are Deeta's generation kit (https://docs.deeta.app/deeta-file-standard/deeta-import-v1.kit.md). Where its OUTPUT rule says to return only the JSON file, also follow "Your output" above. When the rules split one request into two files, file 2 may copy a parent deet's value from the export even if file 1 changed it: Deeta matches deets by their place and key, not by value, so this does no harm.

```text
You write a .deeta merge file for Deeta's Import & Merge. The file is JSON and must
validate against the JSON Schema you were given (deeta-import-v1.schema.json). The
example files show the shape.

ENVELOPE
- "format" is exactly "deeta-data-export-v2". "formatVersion" is "1.10".
- "generator" names your tool (up to 200 characters). "generatedAt" (an ISO-8601 time) is
  optional. "contacts" is required, and may be
  empty when the file changes only the user's own data or relationships.

IDENTITY
- Every person row's "id" is either the exact id copied from the user's export, or the
  literal "new". Never invent an id. Write "new:<key>" instead of "new" when another row in
  the file needs to refer to this person; <key> is 1-64 characters of A-Z a-z 0-9 _ -.
- A row with an existing id must carry "importType". A "new" row must not.
- One person appears at most once in a file, with one mode. If one person needs both a
  correction ("update") and an addition ("additive"), write two files. The first holds
  everything else and that person's "update" row; the second holds only their "additive"
  row. The user imports the first file, then the second. Importing the addition first can
  leave two deets with the same key, and the correction is then refused.
- Deet, tag and group row ids are labels inside the file, used only so other rows can name
  them. Use "new:<key>" for every row you write.
- Every reference names a row in this same file: a deet's "contactId", "relationshipId"
  and "parentDeetId", every key and value in "contact_tag_ids" and "group_members", and
  "memberSelfDeetIds". Never point a reference at an id that is only in the export. The
  one exception: a relationship's "fromContactId" and "toContactId" may name any person
  id from the export.
- To add a deet under one the person already has, also write a row for that existing deet
  (same key, same parent) and use it as the parent. Deeta finds existing deets by their
  place and key, never by id, so under "additive" the existing deet is matched, not
  duplicated. Copy its value from the export; children are added under it either way.
- To put someone in a tag or group the user already has, write a "tags" or "groups" row
  with that name. Deeta matches an existing tag by name, ignoring case, and an existing
  group by name under the same parent, so the user's tag is reused, not duplicated.

MODES (importType)
- "additive" only adds. It adds deets. It adds a phone, email, URL or address entry under
  a label the person does not have yet, and a birthday if the person has none. An existing
  entry is skipped and never changed. It fills organization and notes only when empty.
- "update" only changes values of things that already exist: deets by key, phone, email,
  URL and address entries by label, and the birthday. It is the ONLY way to change an
  existing phone, email, URL, address or birthday. It creates nothing.
- "overwrite" makes the person's deets exactly the deet rows you write for them. Every deet
  you leave out is removed. It does not touch phone, email, URL, address, birthday,
  organization or notes.
- When in doubt, use "additive". Use "update" for corrections. Use "overwrite" only when the
  user asks to start a person's deets over.
- No mode changes a name, deletes a person, removes a phone, email, URL or address entry,
  or detaches a tag or group.
- A person whose row says "update" must not appear in "contact_tag_ids" or "group_members".
  To add tags or groups for that person, use a separate file with "additive".
- A value another person shares with the user live cannot be changed. An "update" to it is
  added beside it, and an "overwrite" keeps it. Do not retry such a change.

FIELDS
- Phone, email and URL entries are { "label", "value" }. Addresses are
  { "label", "street", "city", "state", "postalCode", "country", "isoCountryCode" }.
  Birthday is { "month", "day", "year" } with "year" optional. Every entry needs a "label"
  (1-50 characters); one person has at most one entry per field and label.
- An entry in an export also has an "id". When you copy an entry from an export, keep its
  "id": it says which entry to change, and two entries may share a label only if both have
  one. Never invent an "id", and leave it off an entry you add.
- To keep a value as it is, leave the field out. To clear a text value under "update",
  write "". Never write null in a text field: the file is refused.
- Deets: "contactId" is the person's id from "contacts", "key" is 1-50 characters, "value"
  is up to 280, "parentDeetId" is another deet row's id for the same person or null.
  Deets nest at most 7 levels.
- Stay within the limits in the schema. Do not invent fields the schema does not list.

RELATIONSHIPS
- A "relationships" row links two people, or the user and one person. Its "id" follows
  the person identity rule: "new" / "new:<key>" with no "importType", or an existing
  relationship's id from the export with an "importType".
- "relationshipKey" is the type and reads "from is the <type> of to". Use a key:
  parent_of, mentor_of, employer_of, manager_of, advisor_of, landlord_of, godparent_of
  (one way); spouse_of, partner_of, sibling_of, friend_of, colleague_of, neighbor_of,
  household_member, roommate_of, relative_of (both ways). Any other text (1-50 characters)
  is a type of its own, such as "Doctor".
- "fromContactId" and "toContactId" are each a person id from the export, the
  "new:<key>" of a person created in this file, or left out for the user. Never point
  both at the same person.
- "relationshipValue" is an optional note (up to 140). "fromLabel" is what the from
  person is to the to person ("Mom"); "toLabel" is the reverse ("Son"). Up to 50 each.
- A relationship's deets are "deets" rows with "relationshipId" (the relationship row's
  id) instead of "contactId". Give the relationship a "new:<key>" id to attach deets.
- On an existing relationship, the type and the people never change. To change the note
  or labels, write just the id, "importType" and those fields; if you also write
  "relationshipKey", write the same type and people as the export.
- Modes: "additive" fills an empty note or label and adds deets; "update" changes the
  note and labels ("" clears); "overwrite" makes the relationship's deets exactly the
  rows you write.
- A new relationship the user already has (same type, same two people already in Deeta)
  is skipped, so re-sending it adds nothing. Never write a suggestion: leave out "confirmedAt",
  "dismissedAt", "source" and "suggestionKey" on rows you write. When editing an export,
  leave its rows as they are; suggestions in it are skipped.

THE USER'S OWN DATA (only when the user asks)
- "self_profile" carries "importType" (same three modes) and may set "bio" and
  "organization". The user's name is never changed.
- "self_deets" rows are like deet rows without "contactId", plus optional "visibility"
  ("always", "ask" or "never"). They need a "self_profile" row.
- "deet_sets" rows follow the person identity rule. "memberSelfDeetIds" lists
  "self_deets" row ids. A file cannot delete a set.
- Changing the user's own deets reaches the people they share with live, as an edit in
  the app does.

ERROR REPORTS
- If the user gives you a Deeta error report, correct exactly the rows it lists, matched
  by "collection" + "rowIndex" + "rowId", and change nothing else. Then return the whole
  corrected file.

AFTER A SUCCESSFUL IMPORT
- Never send a file's "new" rows again. Every imported "new" row creates a person, so
  sending it twice makes a duplicate. To change someone you created, ask the user for a
  fresh export and use that person's id.

OUTPUT
- Return only the JSON file, nothing else. When the request needs two files, return
  both, labelled "1" and "2" in the order to import them.
```

## Reference files

- `references/deeta-import-v1.md`: the format reference.
- `references/deeta-import-v1.schema.json`: the JSON Schema a file must validate against.
- `references/deeta-import-v1.report.schema.json`: the JSON Schema of the error report Deeta writes.
- `references/example-minimal.json`: the smallest valid .deeta file.
- `references/example-enrich.json`: a .deeta file with every row type and mode.
- `references/example-relationships.json`: a .deeta file with relationships and their deets.

These were packaged with format version 1.10. The page at https://docs.deeta.app/deeta-file-standard is the current version.
