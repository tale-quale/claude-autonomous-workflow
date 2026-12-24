"""Updates the skill library from the newest release of its source collection.

    python skill_update.py [--library <folder>] [--dry-run] [--edited-since YYYY-MM-DD]

Downloads the release archive, unpacks its `skills/` folder beside the library and
moves in every top-level folder that is new or changed. A folder the owner edited is
skipped, and a folder the collection no longer has is kept; the report names both.
A folder with a file that cannot be read, or that lost a file after the unpacking, is
`failed`: an antivirus can block or delete a downloaded file.
A new or changed folder with a hidden character (a Unicode tag character or a
text-direction control) in a name or a text is `hidden`: it is not moved in, and the
report names it with its first hit. This finds one narrow kind of attack; a skill from
the library stays untrusted text. Design: docs/epics/skill-update-hidden-characters.md.
`--dry-run` changes nothing. `--edited-since` is for the first run, when no state file
exists: a folder without a record is the owner's only when one of its files changed on
or after that date. `--library <folder>` names another library than
~/.claude/skills-archive/.

The state is kept in UPSTREAM.json inside the library: the release, the date and one
checksum per folder, as the collection had it. No model is called, and the keyword run
is never started. Design: docs/epics/skill-library-update.md.
"""

import argparse
import datetime
import hashlib
import http.client
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

SOURCE = "sickn33/agentic-awesome-skills"
RELEASE_URL = "https://api.github.com/repos/{source}/releases/latest"
ARCHIVE_URL = "https://codeload.github.com/{source}/tar.gz/refs/tags/{release}"
HEADERS = {"User-Agent": "skill_update.py", "Accept": "application/vnd.github+json"}
TIMEOUT = 60  # Seconds without a byte from the server.
STATE_NAME = "UPSTREAM.json"
MAX_NAMES = 20
CHUNK = 1 << 20
# Tag characters and text-direction controls: a person does not see them, a model reads them.
HIDDEN = re.compile("[\U000E0000-\U000E007F\u202A-\u202E\u2066-\u2069]")


class UpdateError(Exception):
    """The update stopped, e.g. the download holds too few skill folders."""


class StrandedError(UpdateError):
    """An old folder could not move back into the library; it is still in the temporary folder."""


class Counted:
    """Counts the bytes read, so a download that ends early is noticed."""

    def __init__(self, stream):
        self.stream = stream
        self.size = 0

    def read(self, size=-1):
        data = self.stream.read(size)
        self.size += len(data)
        return data


def latest_release(source):
    """The tag of the collection's newest release."""
    request = urllib.request.Request(RELEASE_URL.format(source=source), headers=HEADERS)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as reply:
        release = json.load(reply).get("tag_name")
    if not release:
        raise UpdateError(f"{source} names no newest release.")
    return release


def download_release(source, release, target):
    """Streams the release archive and unpacks its skills/ folder into target. Returns what `unpack` returns."""
    request = urllib.request.Request(ARCHIVE_URL.format(source=source, release=release), headers=HEADERS)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as reply:
        counted = Counted(reply)
        unpacked = unpack(counted, target)
        while counted.read(CHUNK):
            pass
        expected = reply.headers.get("Content-Length")
        if expected is not None and int(expected) != counted.size:
            raise UpdateError(f"The download of {release} ended early: {counted.size:,} of {int(expected):,} bytes.")
    return unpacked


def unpack(stream, target):
    """Unpacks what is under the archive's skills/ folder into target.

    Returns (the failed folders, {folder name: the files written, relative to the
    folder with `/`}). The first two path parts (`<repo>-<release>/skills/`) are
    dropped. Only plain files and folders are unpacked; a loose file of skills/ is
    left out.
    """
    failed, files = set(), {}
    with tarfile.open(fileobj=stream, mode="r|gz") as archive:
        for member in archive:
            parts = member.name.split("/")
            inside = parts[2:] if len(parts) > 2 and parts[1] == "skills" else []
            if not inside or not (member.isdir() or member.isfile() and len(inside) > 1):
                continue
            member.name = "/".join(inside)
            written = files.setdefault(inside[0], [])
            try:
                archive.extract(member, target, filter="data")
            except (OSError, tarfile.TarError):
                failed.add(inside[0])
                continue
            if member.isfile():
                written.append("/".join(inside[1:]))
    return failed, files


def files_of(folder):
    """(path relative to the folder with `/`, path) of its files, sorted. No __pycache__, no .pyc."""
    found = []
    for root, folders, names in os.walk(folder):
        folders[:] = [name for name in folders if name != "__pycache__"]
        for name in names:
            if not name.endswith(".pyc"):
                path = Path(root) / name
                found.append((path.relative_to(folder).as_posix(), path))
    return sorted(found)


def checksum(folder):
    """SHA-256 over the folder's files: for each the path, a NUL, the size, a NUL, the bytes."""
    digest = hashlib.sha256()
    for relative, path in files_of(folder):
        digest.update(f"{relative}\0{path.stat().st_size}\0".encode("utf-8"))
        with open(path, "rb") as file:
            while data := file.read(CHUNK):
                digest.update(data)
    return digest.hexdigest()


def changed_since(folder, date):
    """True when one of the folder's files changed on or after the date."""
    start = datetime.datetime.combine(date, datetime.time.min).timestamp()
    return any(path.stat().st_mtime >= start for _, path in files_of(folder))


def complete(folder, files):
    """True when every file the unpacking wrote is still there. Only names are checked."""
    return all((folder / relative).is_file() for relative in files)


def code_point(character):
    return f"U+{ord(character):04X}"


def hidden_hit(folder):
    """The folder's first hidden character as (place, code point), or None.

    The place is `name` for the folder's own name, else the file's relative path. A
    file with a NUL byte is not text: only its path is checked.
    """
    if hit := HIDDEN.search(folder.name):
        return "name", code_point(hit[0])
    for relative, path in files_of(folder):
        hit = HIDDEN.search(relative)
        if not hit:
            data = path.read_bytes()
            hit = None if b"\0" in data else HIDDEN.search(data.decode("utf-8", errors="replace"))
        if hit:
            return relative, code_point(hit[0])
    return None


def skill_folders(folder):
    """The names of the folders that hold a SKILL.md directly, sorted."""
    return sorted(entry.name for entry in os.scandir(folder)
                  if entry.is_dir() and (Path(entry.path) / "SKILL.md").is_file())


def read_state(library):
    """The state file's content; an empty dict when there is none."""
    try:
        state = json.loads((library / STATE_NAME).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return state if isinstance(state, dict) else {}


def write_state(library, state):
    temp = library / (STATE_NAME + ".tmp")
    temp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    os.replace(temp, library / STATE_NAME)


def move(source, target):
    """A rename: the temporary folder is on the library's drive."""
    os.rename(source, target)


def replace_folder(old, new, aside):
    """Swaps a library folder for the downloaded one. False when a move failed; the old one is then in place."""
    try:
        move(old, aside)
    except OSError:
        return False
    try:
        move(new, old)
    except OSError:
        try:
            move(aside, old)
        except OSError as error:
            raise StrandedError(f"{old.name} could not move back into the library. It is in {aside}: {error}")
        return False
    return True


def names_line(label, names):
    """`<label>: <count>`, then at most 20 names. A hidden character is written as its code point."""
    if not names:
        return f"{label}: 0"
    shown = ", ".join(names[:MAX_NAMES])
    more = f", and {len(names) - MAX_NAMES} more" if len(names) > MAX_NAMES else ""
    return HIDDEN.sub(lambda hit: code_point(hit[0]), f"{label}: {len(names)}: {shown}{more}")


def update(library, dry_run=False, edited_since=None, latest=None, download=None, out=print):
    """Brings the library to the collection's newest release and prints the report."""
    library = Path(os.path.abspath(library))
    if not library.is_dir():
        raise FileNotFoundError(f"The skill library {library} does not exist.")
    state = read_state(library)
    release = (latest or latest_release)(SOURCE)
    if state.get("release") == release:
        out(f"up to date: {release}, updated {state.get('updated')}")
        return
    records = state.get("folders", {})
    temp = Path(tempfile.mkdtemp(prefix="skills-update-", dir=library.parent))
    stranded = False
    try:
        failed, files = (download or download_release)(SOURCE, release, temp)
        failed = set(failed)
        downloaded = {entry.name for entry in os.scandir(temp) if entry.is_dir()} - failed
        in_library = skill_folders(library)
        found = sum(1 for name in skill_folders(temp) if name in downloaded)
        if 2 * found < len(in_library):
            raise UpdateError(f"The download of {release} holds {found} skill folders, the library holds "
                              f"{len(in_library)}: fewer than half. Nothing changed.")

        sums, hits = {}, {}

        def planned(name):
            """The folder's state. A read error or a lost file is `failed`: an antivirus can cause both."""
            folder = library / name
            try:
                sums[name] = checksum(temp / name)
                if not complete(temp / name, files.get(name, ())):
                    return "failed"
                if not folder.exists():
                    step = "new"
                else:
                    current = checksum(folder)
                    if name in records:
                        edited = current != records[name]
                    else:
                        edited = edited_since is None or changed_since(folder, edited_since)
                    step = "edited" if edited else "unchanged" if current == sums[name] else "updated"
                if step in ("new", "updated") and (hit := hidden_hit(temp / name)):
                    hits[name] = hit
                    return "hidden"
            except OSError:
                return "failed"
            return step

        plan = {name: "failed" for name in failed}
        for name in sorted(downloaded):
            plan[name] = planned(name)
        removed = sorted(entry.name for entry in os.scandir(library)
                         if entry.is_dir() and entry.name not in plan)

        if not dry_run:
            aside = Path(tempfile.mkdtemp(prefix="old-", dir=temp))
            for name, step in sorted(plan.items()):
                if step in ("new", "updated") and not complete(temp / name, files.get(name, ())):
                    plan[name] = "failed"  # A file went missing after the plan.
                    continue
                try:
                    if step == "new":
                        move(temp / name, library / name)
                    elif step == "updated" and not replace_folder(library / name, temp / name, aside / name):
                        plan[name] = "failed"
                except StrandedError:
                    raise
                except OSError:
                    plan[name] = "failed"
            folders = {}
            for name, step in sorted(plan.items()):
                if step in ("new", "updated", "unchanged"):
                    folders[name] = sums[name]
                elif name in records:
                    folders[name] = records[name]  # Edited, failed or hidden: the old record stays.
            write_state(library, {"source": SOURCE, "release": release,
                                  "updated": datetime.date.today().isoformat(), "folders": folders})

        def named(step):
            return sorted(name for name, found_step in plan.items() if found_step == step)
        if dry_run:
            out("dry run, nothing changed:")
        out(f"{release} (was: {state.get('release') or 'none'})")
        for step in ("new", "updated", "unchanged"):
            out(f"{step}: {len(named(step))}")
        out(names_line("edited by you, kept", named("edited")))
        out(names_line("not in the collection, kept", removed))
        out(names_line("failed, kept as they were", named("failed")))
        if hits:  # No line on a clean run, so no line reads as "the skills are safe".
            out(names_line("hidden characters, not taken",
                           [f"{name} ({place}, {point})" for name, (place, point) in sorted(hits.items())]))
    except StrandedError:
        stranded = True
        raise
    finally:
        if not stranded:
            shutil.rmtree(temp, ignore_errors=True)


def main(argv):
    parser = argparse.ArgumentParser(description="Update the skill library from its source collection.")
    parser.add_argument("--library", default=Path.home() / ".claude" / "skills-archive")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--edited-since", type=datetime.date.fromisoformat, metavar="YYYY-MM-DD")
    args = parser.parse_args(argv[1:])
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        update(args.library, args.dry_run, args.edited_since, out=lambda line: print(line, flush=True))
    except (UpdateError, OSError, tarfile.TarError, http.client.HTTPException, ValueError) as error:
        print(f"The update stopped: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
