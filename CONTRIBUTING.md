# Contributing

We welcome respectful, source-grounded additions to `hindu-mythology-characters`.

## Ground Rules
1. **No fabricated names, deeds, quotes, or relationships.** Every new entry or edge must cite a real attested text (e.g., *Mahabharata, Adi Parva*, *Bhagavata Purana*, *Vishnu Purana*, *Ramayana*, *Skanda Purana*, *Periya Puranam*, *Rigveda*).
2. **Iconography status honesty:** Mark `"verified_iconography": "scripture_verified"` **only** after verifying gender, age, species, arm count, complexion, attire, mount, and primary prop. Otherwise use `"tradition_default"` and leave `deeds: []`.
3. **No Sahasranama epithet padding:** Distinct characters, deities, sages, kings, queens, asuras, creatures, and species only. Use `aliases[]` for alternate names/epithets of the same figure.
4. **Devanagari & pronunciation:** When adding `name_hi`, verify spelling carefully and use plain phonetic hints (e.g., `"uh-bhee-MUN-yoo"`).

## Local Development
```bash
pip install -e ".[render]" pytest
python3 scripts/enrich_catalog.py
pytest -q
```
