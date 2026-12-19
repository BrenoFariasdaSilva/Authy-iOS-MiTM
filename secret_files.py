"""Private, collision-safe local exports. Never replace an existing file."""
import os
import stat
import tempfile
from pathlib import Path


def output_dir(value=None):
    if value is None:
        return Path(tempfile.mkdtemp(prefix="authy-migration-"))
    path = Path(value).expanduser().absolute()
    # macOS exposes its system temporary directory through /var -> /private/var.
    temp_root = Path(tempfile.gettempdir()).absolute()
    if path.is_relative_to(temp_root):
        path = temp_root.resolve() / path.relative_to(temp_root)
    # Check every existing component before creation, including the final one.
    for part in (path, *path.parents):
        if part.is_symlink():
            raise ValueError("output path contains a symlink")
    if path.exists():
        if not path.is_dir():
            raise ValueError("output path is not a directory")
    else:
        missing = []
        current = path
        while not current.exists():
            missing.append(current)
            current = current.parent
        for part in reversed(missing):
            part.mkdir(mode=0o700)
    if os.name == "posix" and stat.S_IMODE(path.stat().st_mode) & 0o077:
        raise ValueError("output directory must be private (mode 0700)")
    return path


def write_batch(directory, files):
    """Publish all new files without replacing old ones; clean this batch on failure."""
    directory = output_dir(directory)
    created = []
    try:
        for name, content in files.items():
            if Path(name).name != name or name in ("", ".", ".."):
                raise ValueError("invalid export filename")
            target = directory / name
            fd, temporary = tempfile.mkstemp(prefix=".authy-", dir=directory)
            try:
                with os.fdopen(fd, "wb") as stream:
                    stream.write(content)
                    stream.flush()
                    os.fsync(stream.fileno())
                # A hard link is an atomic, no-clobber publish on local filesystems.
                os.link(temporary, target, follow_symlinks=False)
                created.append(target)
            finally:
                os.unlink(temporary)
        return created
    except BaseException:
        for path in created:
            path.unlink()
        raise
