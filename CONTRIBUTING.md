# Contributing to D.A.M.I.M.I.Q.

Pull requests welcome.

## What we're looking for

- **Working code** in IRIS or ATLAS (per-channel publishers, per-source writeback adapters)
- **Per-domain blocking + matching** for non-asset domains (counterparty, location, employee, etc.)
- **MCP tool extensions** — new tools exposed via the MCP server
- **Vendor adapter scaffolds** for Informatica IDMC, Reltio, Stibo, Profisee, Semarchy
- **Demo recordings** (asciinema, GIF) per runtime
- **Real-world case study writeups** — how you used DAMIQ in production
- **Translations** of the README into other languages
- **DAMIQ-Certified Practitioner curriculum content** (see [`certification/`](certification/))

## What we're NOT looking for

- Reproductions of vendor-proprietary methodology content (Informatica Velocity, IBM IGC frameworks, etc.). DAMIQ is built ground-up from public sources by design.
- Implementations that hard-couple DAMIQ to a specific vendor product without preserving the vendor-neutral interface.
- Real-brand sample data. Use fictitious brands only.

## How to contribute

1. Fork the repo
2. Branch from `main`: `git checkout -b feature/your-thing`
3. Code with type hints, docstrings, error handling, logging — see [`docs/TECH_MEMORY.md`](docs/TECH_MEMORY.md) for style
4. Run any existing tests and add new ones
5. Update [`docs/CHANGELOG.md`](docs/CHANGELOG.md)
6. Submit a PR with a clear description of what changed and why

## Code style

- Python 3.10+
- Type hints on public surfaces
- Docstrings (PEP 257) on public functions and classes
- Logging via `shared/utils/logger.get_logger`
- No top-level imports of heavy ML deps (use lazy imports)
- pydantic v2

## Sample data conventions

- Filename pattern: `{domain}__{source_system}.csv` (double underscore separator)
- Data must be deliberately dirty (typos, casing variance, missing fields, format mismatches) to make the patterns honest
- Brands must be fictitious

## Questions?

Open an issue. Tag it with `question` or the relevant Pantheon stage (`hermes`, `vesta`, `hephaestus`, `iris`, `atlas`, `methodology`, `power-platform`, `runtime-mcp`, etc.).

---

— **Raja Shahnawaz Soni** (maintainer)
