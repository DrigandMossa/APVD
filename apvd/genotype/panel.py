"""Parse a pigmentation genotype panel (TSV, CSV or whitespace separated).

The file needs a locus column and a genotype column.  An animal column is optional and is
used when one file holds several animals.  A '# species: cat' comment line sets the
species when the command line does not.
"""

import re
from typing import List, Optional, Tuple


_LOCUS_NAMES = ("locus", "loci", "gene", "marker", "test", "position")
_GENOTYPE_NAMES = ("genotype", "result", "alleles", "allele", "call", "diplotype")
_ANIMAL_NAMES = ("animal", "name", "id", "sample", "patient", "dog", "cat", "microchip")
_SPECIES_NAMES = ("species",)


def parse_panel(text: str, species: Optional[str] = None, animal: Optional[str] = None
                ) -> Tuple[List[Tuple[str, str]], str, str, List[str]]:
    """Read a genotype panel.

    Returns (rows of (locus, genotype), species, animal name, notes).  The species comes
    from the argument, then a '# species:' comment, then a species column, and defaults to
    dog with a note.
    """
    notes: List[str] = []
    file_species = ""
    for line in text.splitlines():
        m = re.match(r"\s*#\s*species\s*[:=]\s*(\w+)", line, flags=re.I)
        if m:
            file_species = m.group(1).lower()
    rows = [ln for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    if not rows:
        raise ValueError("The genotype panel is empty.")
    delim = "\t" if "\t" in rows[0] else ("," if "," in rows[0] else None)

    def split(line: str) -> List[str]:
        return [c.strip().strip('"') for c in (line.split(delim) if delim else line.split())]

    first = [c.lower() for c in split(rows[0])]

    def find(options):
        return next((first.index(o) for o in options if o in first), None)

    i_locus, i_geno = find(_LOCUS_NAMES), find(_GENOTYPE_NAMES)
    i_animal, i_species = find(_ANIMAL_NAMES), find(_SPECIES_NAMES)
    if i_locus is not None and i_geno is not None:
        body = rows[1:]
    else:                                   # no header: locus and genotype, maybe animal first
        cols = split(rows[0])
        if len(cols) == 2:
            i_locus, i_geno, i_animal, i_species = 0, 1, None, None
        elif len(cols) >= 3:
            i_animal, i_locus, i_geno, i_species = 0, 1, 2, None
            notes.append("No header row, so the columns were read as animal, locus, genotype.")
        else:
            raise ValueError("Could not find a locus column and a genotype column. Add a header row "
                             "(locus, genotype) or use two columns: locus, genotype.")
        body = rows
        if len(cols) == 2:
            notes.append("No header row, so the columns were read as locus, genotype.")

    parsed: List[Tuple[str, str, str, str]] = []     # (animal, species, locus, genotype)
    skipped = 0
    for line in body:
        c = split(line)
        try:
            parsed.append((c[i_animal] if i_animal is not None else "",
                           (c[i_species] if i_species is not None else "").lower(),
                           c[i_locus], c[i_geno]))
        except IndexError:
            skipped += 1
    if not parsed:
        raise ValueError("No usable rows were found. Check the delimiter and the column order.")
    if skipped:
        notes.append("%d row(s) could not be read and were skipped." % skipped)

    chosen = ""
    if i_animal is not None:
        names = list(dict.fromkeys(p[0] for p in parsed if p[0]))
        if len(names) > 1 and not animal:
            shown = ", ".join(names[:5]) + (" ..." if len(names) > 5 else "")
            raise ValueError("The file holds %d animals (%s). Choose one with --animal." % (len(names), shown))
        chosen = animal or (names[0] if names else "")
        if names and chosen not in names:
            raise ValueError("Animal %r is not in the file." % chosen)
        if chosen:
            parsed = [p for p in parsed if p[0] == chosen]

    sp = (species or file_species or next((p[1] for p in parsed if p[1] in ("dog", "cat")), "")).lower()
    if sp in ("canine", "canis"):
        sp = "dog"
    if sp in ("feline", "felis"):
        sp = "cat"
    if sp not in ("dog", "cat"):
        sp = "dog"
        notes.append("No species was given in the file or on the command line, so the panel was read as a dog "
                     "panel. Use --species cat for a cat.")
    return [(p[2], p[3]) for p in parsed], sp, chosen, notes
