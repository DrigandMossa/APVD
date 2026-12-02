"""FASTA export."""

from ..model import Design


def to_fasta(d: Design) -> str:
    lines = [">%s %s bp %s %s" % (d.name.replace(" ", "_"), d.total, d.vector, d.species)]
    lines += [d.seq[i:i + 70] for i in range(0, len(d.seq), 70)]
    return "\n".join(lines) + "\n"
