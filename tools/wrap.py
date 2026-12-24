"""wrap.py: English written as plain paragraphs -> batch output wrapped to the boxes (work/tl/bNNN.out.tsv).

    python -X utf8 tools/wrap.py FILE.. [--fix OUT.tsv]   all entries of FILE go to the batches that hold them;
                                                          --fix: write them as one `batches.py fix` file instead

FILE: `@name` starts a table (script/name.json), `=SLOT text` an entry (table index in hex), the lines after it are further
lines of the same entry, an empty line is a blank line. A line that is too long is broken at a space. Trailing blank lines,
which the scrolling texts need, are taken from the Japanese."""
import re
import sys
from pathlib import Path

import batches
import fit

ROOT = Path(__file__).resolve().parents[1]


def entries(path):
    """(table, slot, [lines])"""
    table, found = None, []
    for line in path.read_text("utf-8").splitlines():
        if line.startswith("@"):
            table = line[1:].strip()
        elif line.startswith("="):
            slot, _, text = line[1:].partition(" ")
            found.append((table, int(slot, 16), [text]))
        elif found:
            found[-1][2].append(line or " ")
    return found


def wrap(line, group, pixels, ruler):
    size = lambda text: next(ruler.lines(group, text))[0]
    out, words = [], line.split(" ")
    current = words[0]
    for word in words[1:]:
        if size(f"{current} {word}") > pixels:
            out.append(current)
            current = word
        else:
            current += " " + word
    return [*out, current]


def convert(paths):
    """{id: English}"""
    groups, budgets, ruler = batches.boxes()
    slots = {(path.stem, slot): e for path, _, es in batches.docs() for e in es for slot in e["slots"]}
    done = {}
    for path in paths:
        for table, slot, lines in entries(path):
            entry = slots[table, slot]
            group = min(groups[entry["id"]], key=lambda g: budgets[g][0])
            while len(lines) > 1 and lines[-1] == " ":
                lines.pop()
            text = "\\n".join(part for line in lines for part in wrap(line, group, budgets[group][0], ruler))
            text = re.match(" ?", entry["jp"])[0] + text.strip(" ")
            tail = re.search(r"(?:\\n )*$| $", entry["jp"])[0]
            if entry["id"] in done:
                sys.exit(f"{path}: {table} {slot:02X} is written twice")
            done[entry["id"]] = text + tail
    return done


def main(argv):
    if not argv or "--help" in argv:
        sys.exit(__doc__)
    out = batches.opt(argv, "--fix")
    done = convert([Path(a) for a in argv])
    if out:
        (ROOT / out).write_text("".join(f"{k}\t{v}\n" for k, v in done.items()), "utf-8", newline="\n")
        return
    for batch in batches.existing():
        ids = [row[0] for row in batches.read_tsv(batch)]
        kept = dict(batches.read_out(batch.stem))
        rows = {i: done.get(i, kept.get(i)) for i in ids if i in done or i in kept}
        batch.with_suffix(".out.tsv").write_text("".join(f"{k}\t{v}\n" for k, v in rows.items()), "utf-8", newline="\n")
        print(f"{batch.stem}: {len(rows)} of {len(ids)}")


if __name__ == "__main__":
    main(sys.argv[1:])
