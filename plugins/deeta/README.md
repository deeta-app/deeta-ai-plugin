# Deeta

Deeta is an iPhone, iPad and Apple Watch app that keeps what you know about the people in your life: their contact details, and "deets" such as a coffee order, an anniversary or the names of their kids. It starts with the contacts already on your iPhone and stays synced with Apple Contacts both ways.

This plugin lets Claude put what you tell it into Deeta. Say what to add or correct, such as "Maya's coffee order is an oat flat white", or paste your notes from a meeting. Claude writes a `.deeta` file, and you import it in Deeta under **Settings → My Data → Import Data → Import & Merge…**. Deeta shows a preview of every change, and nothing is saved until you confirm.

## What it does

- Adds people, deets, dates, tags, groups and relationships, and corrects what's already there.
- Asks for a current export from Deeta (**Settings → My Data → Export My Data**) before it writes a file that touches people you already have, so it adds only what's new.
- Checks the file before it gives it to you. When Claude can run code, it runs `skills/deeta/scripts/check_deeta.py`.

## What it reads, runs and sends

- It reads only what you give it in the conversation, such as your export from Deeta.
- Before it writes a file, it opens two public pages to check for a newer format version or a direct connection: https://docs.deeta.app/deeta-file-standard and https://deeta.ai/skill. It sends nothing to them.
- `check_deeta.py` runs where Claude runs code. It reads only the file it's given and makes no network requests. It uses the `jsonschema` Python package for the schema check, and if that isn't installed the skill tells Claude to run `pip install jsonschema`.
- Nothing goes to Deeta's servers. You get the file and import it on your own device.

Privacy: https://deeta.app/privacy

## Install in Claude Code

```
/plugin install deeta --marketplace deeta-app/deeta-ai-plugin
```

## Other assistants

The same skill works with ChatGPT, Gemini and Grok. See https://deeta.ai/skill.
