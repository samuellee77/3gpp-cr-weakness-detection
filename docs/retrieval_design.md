# Shared retrieval tool: design sketch

**Goal:** given a CR, return the passages of spec text needed to judge whether that CR introduced a weakness. Each passage is quoted exactly as it read at the right version and says why it was returned. A's P1 checker, B's P2 checker, C's P3 checker and the LLM verify step all call the same function, so nobody writes their own search.

```
CR  ──► cr_change()  ──► Change (what was edited)  ──► retrieve()  ──► [Hit, Hit, ...]  ──► checkers / LLM
```

---

## 1. What we can search (from the Drive)

| Source | Specs | What it gives us |
|---|---|---|
| `specs/<spec>/snapshots/vXX_XX_XX/clauses.jsonl` | 38.321 (70 versions), 24.501 (about 100 versions), 33.501 | Clause text at every version. Fields: `clause_num`, `clause_title`, `text`, `parent`, `is_leaf`, `content_hash` |
| `specs/38321/clause_kg/clause_bullets/*.json` | 38.321 only | Each clause already split into statements (`bullet_texts` + `bullet_spans`). This makes a good search unit. |
| `specs/38321/cr_clause_changes.jsonl` | 38.321 only | CR → clauses touched, `from_version` → `to_version` |
| `*_project/unfixed_weaknesses.json` | all three | For 24.501 and 33.501, the only source of a CR's `base_version` / `introduced_version` |
| `definition.json` + `index.json` | 3GPP terms (TR 21.905-style) | 3,161 definitions and abbreviations, with a normalized name index |
| `ie.json` | **TS 38.331 ASN.1 only, V19.3.0 only** | 27,578 RRC information elements: definition, parent/child, `definition_clause`. No 38.331 body text. |
| `*_project/CR/*.docx` | all three | The original redlines (tracked changes) |

**Gaps to raise with the TA:**
- No 38.331 or 38.304 clause text. Two of the 5 confirmed examples (eRedCap, UAV) need it.
- No 23.501, even though 24.501 suspects cite it in `external_source`.

---

## 2. Unit of retrieval: a *passage*

Search over sentences or bullets, not whole clauses. Clauses like 5.4.4 are several thousand characters long, and the checkers compare individual sentences.

```python
@dataclass(frozen=True)
class Passage:
    spec: str          # "38.321"
    version: str       # "17.0.0"  (always the version the CR applies to, never "latest")
    clause: str        # "5.4.4"
    pid: str           # "38.321@17.0.0#5.4.4#3": stable id, e.g. for caching and evidence
    text: str          # exact text: quotes must be checkable against it
    kind: str          # "sentence" | "bullet" | "table_row" | "definition" | "ie"
```

- **38.321:** use `clause_bullets` when the bullet's `content_hash` matches the snapshot clause. Otherwise split sentences ourselves.
- **24.501 / 33.501:** split sentences ourselves: `(?<=\.)\s+(?=[A-Z])`, plus `1>`/`2>` lines and `|` table rows as their own passages.
- **Definitions / IEs:** one passage per entry. The version is fixed (V19.3.0 for `ie.json`); mark them as `kind="definition"`/`"ie"` so nobody mistakes them for clause text.

---

## 3. Public API (`common/retrieve.py`)

```python
def corpus(spec, version) -> list[Passage]
    """All passages of one spec at one version (cached on disk under data/cache/)."""

def cr_change(spec, cr) -> Change
    """What the CR edited."""

@dataclass
class Change:
    spec: str; cr: str
    before: str; after: str              # versions
    clauses: list[str]                   # clauses the CR touched
    added: list[Passage]                 # passages present after but not before
    removed: list[Passage]
    terms: list[str]                     # identifiers pulled from added + removed text

def retrieve(query, spec, version, *, k=20, focus=None, cross_spec=True, exclude=()) -> list[Hit]
    """query: a Change, a Passage, or free text.
       focus: None | "P1" | "P2" | "P3", which kind of related text to prefer."""

@dataclass
class Hit:
    passage: Passage
    score: float
    reasons: list[str]    # e.g. ["term:sr-ProhibitTimer", "cites:5.4.5", "bm25"]

def expand(change, hits, ask_llm, rounds=3) -> list[Hit]
    """Multi-round retrieval: the LLM names terms it still needs, we retrieve again; stops when no new passages appear."""
```

**`cr_change`** gets the edit from the difference between snapshots: passages in the `after` version that weren't in `before`, and vice versa. That works the same way for all three specs.

**Caveat:** one version step can contain several CRs, so the diff may include other CRs' edits.
- **38.321:** keep only clauses listed for this CR in `cr_clause_changes.jsonl`.
- **Later (v2):** read the CR `.docx` tracked changes (`w:ins`/`w:del`) for exact attribution.

---

## 4. How `retrieve` finds passages: several *channels*, then merge

Each channel returns a ranked list and adds its name to `Hit.reasons`. Results are merged by **reciprocal rank fusion**: score $= \sum_{\text{channels}} 1/(60 + \text{rank})$. That way no channel's raw scores need tuning against another's.

| # | Channel | How | Why |
|---|---|---|---|
| 1 | **Terms** (exact) | Pull identifiers from the query: camelCase / hyphenated names (`sr-ProhibitTimer`, `ltm-Candidate-TimeAlignmentTimer`), `X MAC CE`, `X BSR`, message names in capitals (`DEREGISTRATION REQUEST`), field names (`Cell info IDij`). Normalize like `index.json` (NFKC, punctuation folding, lowercase) and find every passage containing them. | Catches the A1 cases (same field defined differently). Cheap and precise. |
| 2 | **Citations** (both directions) | Follow `(see clause X)`, `as specified in clause X`, `TS 38.331 [5]` from the query, **and** find passages that cite the query's clauses | CR1171: 5.4.4 cites 5.4.5 |
| 3 | **Structure** | Parent clause, sibling clauses, sibling branches (`1>`/`2>` levels, `- if` / `- else`), table rows next to the text | P2: complete branch context |
| 4 | **Keywords (BM25)** | Standard keyword ranking over passages, using the `rank_bm25` package | Related wording that isn't an exact identifier |
| 5 | **Dictionary** (cross-spec) | Look up the query's terms in `index.json` → `definition.json` / `ie.json`. Return the definition and, for IEs, `definition_clause`. | P1: what the object *is*; 38.331 parameters used in 38.321 |
| 6 | **Embeddings** (optional, v3) | A sentence-embedding model over passages | Same rule in different wording (e.g. 5.31.2's "if a MAC PDU … includes …: cancel …") |

### `focus` adjusts the channels

| focus | Prefer | Example extra filter |
|---|---|---|
| `P1` definition/scope | terms + dictionary; clauses 3.x (definitions) and 6.x (formats/tables) | passages with "length of the field", "value range", tables |
| `P2` branches/conditions | structure + citations | all branches of the same `if` block, "unless", "except", "prior to" |
| `P3` state/timing/process | terms + citations, restricted to state verbs | passages with start/stop/restart/expire/trigger/cancel/set/reset/pending, touching the same terms |

---

## 5. How each of us uses it

| Who | Call | Then |
|---|---|---|
| **A** (`a/verify.py`) | `retrieve(change, spec, after, k=15)` | Put the hits in the `<clauses>` block instead of only the clauses the suspect mentions by number. The LLM can now see "it's stated in another clause". Quote checking stays the same: check against `Passage.text`. |
| **A** (P1 checker) | `retrieve(term, spec, v, focus="P1")` for each term in `change.terms` | Compare sizes/ranges across the hits |
| **B** (P2 checker) | `retrieve(change, spec, after, focus="P2")` | Build the condition tree from the branch passages |
| **C** (P3 checker) | `retrieve(change, spec, after, focus="P3")` | Pair cancellation/stop rules. Replaces the hard-coded "(clause X)" pairing in `c/p3_check.py`, and finds rules worded differently. |
| **Fix tracking** (B) | `retrieve(hit.passage, spec, latest)` | The same passage at the latest version, to decide FIXED / UNFIXED |
| **LLM multi-round** | `expand(change, hits, ask_llm)` | Implements the slide's "extract keywords round by round" idea |

---

## 6. How we know it works: evaluation

**Gold set (hand-checked):** the confirmed examples.

| CR | Edited | Must retrieve |
|---|---|---|
| 2204250 (CR1171) | 5.4.5 | 5.4.4 SR cancellation sentence |
| 2208966 | 6.1.3.62 | 6.1.3.61 Cell info IDij length |
| 2314030 (CR1695) | 6.2.4 text | 6.2.4 LCID table rows 23–38 |
| 2098 | 5.36.x | 5.36.3 branch text |

**Silver set (automatic, noisy):** 290 of the 318 entries in `38321_project/unfixed_weaknesses.json` have `evidence_other_text`. It names the clauses the earlier tool used (e.g. `"5.9 (v19_03_00): ..."`). Pull out the clause numbers and use them as labels. The 24.501 entries have `evidence_at_introduction` keyed by clause.

**Metric:** recall@k, the share of cases where every needed clause appears in the top $k$ hits (report $k = 5, 10, 20$). Keep a script, `tests/eval_retrieve.py`, that prints this table, and rerun it whenever retrieval changes. A change that lowers recall doesn't get merged.

---

## 7. Files

```
common/
  data.py          # load_suspects(spec), snapshot(spec, v), versions(spec), cr_versions(spec, cr)
  passages.py      # corpus(): splitting into sentences/bullets/table rows, cached
  retrieve.py      # cr_change(), retrieve(), expand(), the channels
tests/
  test_retrieve.py # gold set: must pass
  eval_retrieve.py # recall@k on gold + silver
data/cache/        # gitignored: passage lists and BM25 indexes per (spec, version)
```

A's `snap` / `cr_versions` / `latest` move from `a/p1_check.py` into `common/data.py`; `a/` and `c/` import from there.

---

## 8. Build order

| Version | Contents | Unblocks |
|---|---|---|
| **v0** | `data.py`, `passages.py`, `cr_change`, channels 1–3 (terms, citations, structure), 38.321 only, gold test passing | Everyone can start using it; A's verify step gets real context |
| **v1** | BM25 + dictionary channels, 24.501 and 33.501, `focus`, recall@k script | P1/P2/P3 checkers on all specs |
| **v2** | `expand()` LLM multi-round; CR `.docx` tracked-change parsing | Better recall on A2 "missing requirement" cases |
| **v3** (optional) | Embeddings | Rules worded differently |

### v0 status (built)

`common/data.py`, `common/passages.py` and `common/retrieve.py` exist; `tests/test_retrieve.py` passes on 3 gold cases (ranks 1, 9, 8 of 20).

```python
from common.retrieve import cr_change, retrieve
ch = cr_change('38.321', '2204250')            # what CR1171 edited
for h in retrieve(ch, '38.321', ch.after, k=10):
    print(h.passage.clause, h.reasons, h.passage.text)
retrieve(ch.only(['6.1.3.62']), ...)           # narrow a multi-clause CR to the clause a suspect is about
retrieve(some_passage, ...)                     # or start from a single passage / free text
```

How v0 differs from the sketch above:
- **No `focus` / `cross_spec` / `expand` yet.** `retrieve(query, spec, version, k, exclude)` only.
- **The query's own passages are never returned.** A `Change` excludes everything it added. If the problem is between two edited passages (the CR1695 text vs table case), query from one edited passage instead, as the gold test does.
- **Extra channels:**
  - table rows are linked to their `Table X:` caption, and a "Table X" reference returns those rows, numbers in range first;
  - a field the query redefines returns other definitions of the same field first.
- **Not used yet:**
  - `clause_bullets` (we split sentences ourselves);
  - an on-disk cache (everything is cached in memory, and a query takes well under a second).
- **38.321 only in practice.** The loaders accept 24.501 and 33.501, but `cr_change` needs the CR's versions, and for those specs they come from the suspect list.

**Ownership:** C builds v0–v1 (shared code). A owns `expand()` (it's the LLM side). B owns the fix-tracking call. Everyone adds gold cases from their Week 3 examples.

---

## 9. Open questions for the TA

1. Can we get 38.331 / 38.304 (and 23.501) clause text, or should cross-spec retrieval stop at `ie.json` / `definition.json`?
2. Should retrieval be judged against the CR's own version only, or also against later versions (for fix tracking)?
3. Is there a preferred way to attribute edits when several CRs land in the same version: snapshot diff or `.docx` redlines?
