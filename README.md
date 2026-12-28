# fuzzy-vault

Searches the notes of an Obsidian vault by name, tag, heading and text at once, and prints ranked results as JSON lines. Written in [Blood](https://github.com/anomalyco/blood) as the backend of a [snacks.nvim](https://github.com/folke/snacks.nvim) picker.

This is meant to be a useful tool, but it's also an experiment: a way to play with Blood and see how it feels. Blood is in early pre-alpha, so a new release may break the build. `package.blood` pins the version that works.

```sh
fuzzy-vault [--archive] [--] VAULT... QUERY
fuzzy-vault -v | --version
```

## How it searches

- Every word of the query must match, but each can match in a different place.
- Names, tags and headings match fuzzily. Text must contain the word as typed.
- Lowercase words ignore case, in any script. A capital letter makes that word case-sensitive.
- `е` and `ё` are the same letter.
- `#word` searches tags only.
- An empty query lists all notes, most recently changed first.

The score is the sum of the best match per word in each place: name 100, tag 60, heading 30, text 10. The weights are at the top of `search.blood`.

Hidden folders and the vault's top-level `templates` and `attachments` are skipped. So is `archive`, unless `--archive` is given.

## Install

[Releases](https://github.com/religiosa1/fuzzy-vault/releases) have binaries for Linux x86-64 (needs a CPU with AVX2 and glibc 2.34 or newer) and Apple Silicon Macs (macOS 15 or newer). Unpack one and put `fuzzy-vault` in your `PATH`.

The Mac binary isn't notarized. If macOS blocks it, run `xattr -d com.apple.quarantine fuzzy-vault`.

## Build

Needs Blood and Clang 16 or newer.

```sh
blood pkg fetch
blood test
blood build fuzzy_vault.main -o fuzzy-vault
install -m755 fuzzy-vault ~/.local/bin/
```

## Neovim

[`examples/snacks.lua`](examples/snacks.lua) is a complete picker for snacks.nvim, with match highlighting and preview. Copy it to `~/.config/nvim/lua/fuzzy_vault.lua` and map a key:

```lua
vim.keymap.set("n", "<leader>Ns", function()
  require("fuzzy_vault").open { dirs = { "~/notes" } }
end, { desc = "Search obsidian notes" })
```

`<a-i>` includes the archive.

## Benchmarks

```sh
blood bench search_bench.blood   # matching only, over 150 generated notes
scripts/bench.py VAULT [QUERY...] # whole runs of the installed program on a real vault
```

Matching all 150 generated notes takes between 1.3 ms (`Фонарь`, case-sensitive) and 2.9 ms (a single letter). A whole run, including process startup and reading the files, takes 4 to 7 ms on a small real vault (0.5 MB). Both were measured on a laptop, with the files already in the disk cache.

## Possible future work

Nothing here is promised.

**The snacks query grammar.** Snacks applies it in its own matcher, which live pickers like this one bypass, so the backend would have to parse it:

| Syntax | Meaning |
|---|---|
| `!word` | the note must not contain `word` |
| `'word` | exact match instead of fuzzy |
| `'word'` | exact match of a whole word |
| `^word` | starts with `word` |
| `word$` | ends with `word` |
| `one \| two` | either word |
| `field:word` | search one field only |
| `note.md:12:3` | open at that line and column |
| `query -- --flag` | pass extra flags to the backend, such as `--archive` |

To decide: whether `!word` checks every place or only names and tags, and what `^` and `$` anchor to in text (probably the line). Blood's `fuzzy` package already parses `!`, `'`, `^` and `$`.

**Search type specifiers.** `#word` already searches tags only. The `field:word` form could cover every place: `name:`, `tag:`, `heading:` and `text:`, and perhaps `dir:` and `alias:` for Obsidian aliases, which aren't searched yet. The exact set is to be decided. Only known field names should count, so that searching for `https://…` still works.

## License

[MIT](LICENSE)
