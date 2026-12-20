# Deeta plugin for Claude

The Deeta skill as a Claude plugin. It writes `.deeta` files that you import into the Deeta app. What it does, and what it reads and sends, is in [plugins/deeta/README.md](plugins/deeta/README.md).

## Install

- **Claude (web, desktop and mobile):** add Deeta from Claude's plugin directory.
- **Claude Code:**

  ```
  /plugin install deeta --marketplace deeta-app/deeta-ai-plugin
  ```

  On Claude Code before 2.1.275, run `/plugin marketplace add deeta-app/deeta-ai-plugin`, then `/plugin install deeta@deeta-ai`.

- **ChatGPT, Gemini, Grok, or Claude without plugins:** download the skill from https://deeta.ai/skill.

## Layout

- `.claude-plugin/marketplace.json`: the marketplace, for Claude Code.
- `plugins/deeta/`: the plugin. `skills/deeta/` holds SKILL.md, the checker in `scripts/` and the format files in `references/`.
- `tests/`: test files for the checker.

## Tests

```
pip install jsonschema
python3 tests/run_tests.py plugins/deeta/skills/deeta
```

It exits 0 when every test file gets the expected result.

The files here are generated from Deeta's website source, so a change made here directly is overwritten by the next release.

## License

MIT. See [LICENSE](LICENSE).
