# APVD — Animal Pigmentation Vector Designer

Design gene-transfer vectors (AAV, lentivirus or plain plasmid) that change melanin
pigmentation in **dogs and cats**, in three compartments:

| Compartment | What makes the pigment | What the designer knows about it |
|---|---|---|
| **Coat** | hair-bulb melanocytes, refilled from melanocyte stem cells at every hair cycle | an episomal vector colours only the hairs growing now; lasting change needs the stem cell, and that makes it irreversible |
| **Skin** (nose leather, eye rims, footpads) | basal epidermal melanocytes that hand melanosomes to keratinocytes | the only group here with a real veterinary indication (solar dermatitis / SCC risk on an unpigmented nasal planum) |
| **Iris** | post-mitotic iris stromal melanocytes | one dose can last for life — and so can uveitis, pigment dispersion, glaucoma or sight loss |

APVD is built on the architecture of the **CVD** cancer vector designer: the same
`Config → build_design → Design` pipeline, the same prebuilt-option ranking with
explanations and measured modifications, and the same analysis→suggestion flow — where CVD
reads copy-number segments and calls aneuploidy, APVD reads a **coat-colour genotype panel**,
predicts the animal's current pigment phenotype and suggests designs for the colour you want.

Standard library only, Python 3.8+. No runtime dependencies.

---

## Read this first

Changing an animal's colour for appearance alone gives the animal **no medical benefit**, and
every procedure involved (injection, sedation or anaesthesia, repeat dosing) carries risk the
animal cannot consent to. Appearance is not a clinical indication.

That judgement is built into the program rather than bolted on:

- every design records a `--purpose` (`research`, `clinical`, `cosmetic`) and the checks say
  plainly what that purpose means;
- strategies with no veterinary indication behind them are marked **appearance only** and are
  flagged in every summary;
- **nothing in the 100-point ranking rewards a cosmetic goal**;
- `Help → Welfare, ethics and safety` (and `apvd/welfare.py`) carries the specific risks:
  melanocytes are the melanoma lineage, forced melanin synthesis makes reactive quinones in
  cells that cannot handle them, the eye is a one-way door, patchiness is the normal outcome,
  vector shedding matters in an animal that lives with people, and coat colour is identity
  paperwork.

Producing virus needs institutional biosafety approval; animal work needs ethics/IACUC (or
equivalent) approval; a veterinary product needs regulatory authorisation.

---

## Install and run

```bash
git clone https://github.com/DrigandMossa/APVD.git
cd APVD
python -m apvd                 # graphical window
python -m apvd --wizard        # text prompts instead
python -m apvd --list          # species, strategies, genes, loci and parts
```

`pip install -e .` also gives you an `apvd` command. The window needs tkinter
(`sudo apt install python3-tk` on Debian/Ubuntu); every command-line mode works without it.
For a double-clickable Windows build with no Python at all, see
[Standalone executables](#standalone-executables-apvda--apvdaexe) below.

---

## Standalone executables (APVDA / APVDA.exe)

A single-file build with no install and no Python on the target machine, made the same way
as CVD's: `apvd.spec` is the PyInstaller recipe and `console=True` is deliberate — a
windowed build opens the designer fine but silently discards the output of `--list`,
`--panel` and one-shot runs, which would make the command-line modes useless. The console
window behind the designer is the cost.

**On GitHub (no local toolchain).** Actions → **Build executables** → *Run workflow*, or
push a `v*` tag. Windows, Linux and macOS runners each run the tests, freeze the binary,
smoke-test it (`--version`, `--list`, a panel→design run, a ranking run) and upload
`APVDA-windows-x64.zip`, `APVDA-linux-x64.tar.gz` and `APVDA-macos-arm64.tar.gz` — each
holding the binary, this README and an example cat panel. On a tag they are also attached
to the release.

**Locally on Windows.** With Python 3.8+ on PATH, from the repo folder:

```bat
build_windows.bat
```

That installs PyInstaller, runs the tests, builds `dist\APVDA.exe`, smoke-tests it and
packs `APVDA-windows.zip`. On any platform, `pyinstaller apvd.spec` on its own is enough.

The binaries are not code-signed, so Windows SmartScreen will say the publisher is
unknown: *More info → Run anyway*.

---

## The three things it does

### 1. Build a vector

```bash
# rescue dilution (d/d) in a cat, AAV, melanocyte-restricted promoter
python -m apvd --species cat --strategy resc --gene MLPH --vector aav --out out

# darken a red dog with its own MC1R agonist, lentivirus into coat
python -m apvd --species dog --strategy eumel --gene CBD103 --vector lenti --compartment coat

# lighten with secreted ASIP from a keratinocyte promoter
python -m apvd --strategy pheo --gene ASIP --promoter K14min --seq asip.fasta

# knock tyrosinase down (shRNA)
python -m apvd --strategy guide --gene TYR --target GCACCTGTTAACGCGGATAAA
```

Writes GenBank (`.gb`), FASTA, a circular SVG map and a text summary, and prints the element
table plus the design checks.

### 2. Rank prebuilt options

```bash
python -m apvd --strategy resc --gene TYRP1 --rank --explain all --export-options
```

Every vector × layout combination is built, **modified** where the part library allows (each
change rebuilt and measured), scored out of 100 and ranked:

```
Rank Score  Vector      Layout                                        Cassette  Capacity
1    95     Lentivirus  full tyrosinase promoter/enhancer (TYR)        4,690     fits (59%)
2    92     Lentivirus  compact melanocyte promoter (TYRmin)           2,760     fits (34%)
...
6    70     AAV         full tyrosinase promoter/enhancer (TYR)        4,348     fits (93%)
```

packaging capacity 30 + target compartment 25 + cell-type restriction and strength 20 +
insert vs vector genome 15 + vector safety profile 10. Options that exceed their vector's
capacity score 0 and rank last, closest fit first. `--explain N` gives the reasoning, the
score breakdown, a line against every other option, and the modification log.

The compartment is what separates the vectors: **coat favours lentivirus** (it has to survive
the hair cycle), **iris favours AAV** (post-mitotic cells keep the episome, and AAV is the one
with an intraocular safety record).

### 3. Read a genotype panel and get suggestions

```bash
python -m apvd --example-panel panel.tsv --species cat   # synthetic example
python -m apvd --panel panel.tsv --want black            # analyse and suggest
python -m apvd --panel panel.tsv --want black --design-from-panel 1 --out out
```

A panel is a two-column file (`locus`, `genotype`); `animal` is optional, and a
`# species: cat` comment names the species. Locus labels are forgiving (`B`, `b locus`,
`TYRP1`, `B (TYRP1)` all match) but **allele case is respected**, because `B/B` is not `b/b`.

The analysis predicts coat, skin and iris separately, then suggests designs that match the
*mechanism* the genotype implies — rescue what is broken, switch what is only switched, and
say plainly when nothing can work (no payload acting inside a melanocyte can colour white
skin that has no melanocytes). Each suggestion carries its reversibility, and the list always
ends with "test it in cultured melanocytes first".

Supported loci:

- **Dog**: E (MC1R), K (CBD103), A (ASIP), B (TYRP1), D (MLPH), M (PMEL/merle), S (MITF),
  C (TYR), SLC45A2, ALX4
- **Cat**: A (ASIP), O (ARHGAP36, X-linked orange), B (TYRP1), C (TYR: colourpoint, sepia,
  mink, albino), D (MLPH), W (KIT), E (MC1R/amber)

---

## Strategies

| Key | Strategy | Default compartment | Typical payloads |
|---|---|---|---|
| `eumel` | switch to eumelanin (darken) | coat | CBD103, MC1R, POMC, TYR, DCT |
| `pheo` | switch to pheomelanin (lighten to red/yellow) | coat | ASIP, AGRP |
| `resc` | rescue a pigment-gene loss | coat | MLPH, TYRP1, TYR, SLC45A2, OCA2, RAB27A |
| `skin` | pigment unpigmented skin / nose leather / footpads | skin | TYR, KITLG, EDN3, POMC |
| `iris` | darken the iris | iris | TYR, OCA2, TYRP1 |
| `guide` | knock down (shRNA) or edit (sgRNA) | coat | TYR, ASIP, TYRP1, MC1R, ARHGAP36 |
| `model` | pigmentation research model | — | any |

Promoters include the melanocyte-restricted set (`TYR`, `TYRmin`, `TYRP1`, `DCT`, `MITF-M`)
and the keratinocyte set (`K14`, `K14min`) for secreted payloads, as well as the usual
constitutive ones. The designer **errors** if you put a non-secreted payload behind a
keratinocyte promoter (the protein would never reach a melanosome) and **warns** whenever an
unrestricted promoter would make a pigment enzyme in fibroblasts and endothelium.

## Options

Run `python -m apvd --help` for the full list. The ones worth knowing:

| Option | What it does |
|---|---|
| `--species dog\|cat` | which library to use (default dog, or the species named in a panel) |
| `--purpose research\|clinical\|cosmetic` | recorded in every check and report |
| `--compartment coat\|skin\|iris` | overrides the strategy's own default |
| `--seq FILE\|SEQUENCE` | the payload ORF (dog/cat orthologue, not human or mouse) |
| `--override ID=SEQ` | replace an `N` placeholder element with a verified sequence |
| `--rank`, `--explain N\|all`, `--use-option N`, `--no-optimize`, `--export-options` | the ranking modes |
| `--panel FILE`, `--animal`, `--want`, `--design-from-panel N`, `--example-panel FILE` | the genotype modes |
| `--strict` | exit 1 if any design check reports an error |

## Layout

```
apvd/
  model.py          Config, Feature, Design, LocusCall, PigmentResult, Recommendation
  welfare.py        the welfare/ethics/regulatory text every output carries
  parts/            elements, genes, species loci and genotypes, strategies, enzymes
  design/           builder (Config -> Design) and sequence checks
  ranking/          generate, modify, score, rank and explain prebuilt options
  genotype/         panel parsing, phenotype prediction, suggestion rules, reports
  export/           GenBank, FASTA, SVG map, text summary
  cli/              argument parsing, ranking mode, wizard, dispatch
  gui/              tkinter window and the genotype panel window
tests/              59 tests: design, genotype rules, ranking and the CLI
```

## Limits

Library lengths are typical values; elements written as runs of `N` need verified sequences
before cloning. A panel genotype predicts a phenotype, it does not measure one. Transduction
is never uniform, so the honest expectation of any design here is a patchy or roan result, not
an even colour. The scores rank the options generated here against each other — a high score
means the best fit among them, not a prediction of titer, of how much pigment you will get, or
of whether the work should be done at all.

## Tests

```bash
python -m pytest -q
```
