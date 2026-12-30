"""Machine-local settings, Git preconditions and filesystem primitives."""
import contextlib
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import stat
import subprocess
import sys
from urllib.parse import urlsplit
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/preservation'))
import inventory
import preserve
from preserve import require, digest, validate_path

HEX = re.compile('[a-f0-9]{64}')
STAMP = re.compile(r'[a-zA-Z0-9][a-zA-Z0-9._-]{0,79}')


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')


def uid():
    return uuid.uuid4().hex


def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')) + '\n').encode()


def fingerprint(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    def strict(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), f'Duplicate keys in {path}')
        return obj
    return json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=strict)


def safe(path):
    """Reject links along the entire route, including broken links and junctions."""
    for part in (*reversed(path.parents), path):
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        require(not stat.S_ISLNK(info.st_mode) and
                not (getattr(info, 'st_reparse_tag', 0) & 0x20000000),
                f'Unsafe link or junction at {part}')
        if part == path and not stat.S_ISDIR(info.st_mode):
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, f'Unsafe file or hard link at {path}')
    return path


def child(root, name):
    validate_path(name)
    require(all(len(c.encode('utf-16-le')) <= 510 and not re.search(r'~\d+(?:\.|$)', c)
                for c in name.split('/')), f'Unsafe Windows name {name}')
    return safe(root / name)


def placeholder(path):
    return bool(getattr(path.stat(), 'st_file_attributes', 0) & (0x1000 | 0x40000 | 0x400000))


def available(path, hydrate=False):
    safe(path)
    require(path.is_file(), f'Incomplete transfer. Missing {path}. Wait for sync and retry.')
    require(hydrate or not placeholder(path),
            f'Unreadable OneDrive placeholder {path}. Use Always keep on this device or receive --hydrate.')


def publish(path, write, replace=False, expected=None, before_commit=None):
    """Flush a private sibling, then publish without clobbering another writer."""
    safe(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name('.winter-' + uid() + '.part')
    try:
        with tmp.open('xb') as out:
            write(out)
            out.flush()
            os.fsync(out.fileno())
        if expected is not None:
            require(digest(tmp) == expected, f'Copy checksum mismatch {path}')
        safe(path)
        if before_commit:
            before_commit()
        if replace:
            os.replace(tmp, path)
        elif os.name == 'nt':
            os.rename(tmp, path)  # Windows fails if a destination already exists.
        else:
            os.link(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def save(path, value, replace=False):
    data = encode(value)
    publish(path, lambda f: f.write(data), replace, fingerprint(data))


def copy(source, target, sha, replace=False, before_commit=None):
    safe(source)

    def stream(out):
        with source.open('rb') as inp:
            shutil.copyfileobj(inp, out, 1024 * 1024)
    publish(target, stream, replace, sha, before_commit)


def space(path):
    while not path.exists():
        path = path.parent
    return shutil.disk_usage(path).free


def accounts():
    found = [os.getenv(k) for k in ('OneDrive', 'OneDriveConsumer', 'OneDriveCommercial')]
    if os.name == 'nt':
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\OneDrive\Accounts') as key:
                for i in range(winreg.QueryInfoKey(key)[0]):
                    try:
                        with winreg.OpenKey(key, winreg.EnumKey(key, i)) as sub:
                            found.append(winreg.QueryValueEx(sub, 'UserFolder')[0])
                    except OSError:
                        continue
        except OSError:
            pass
    return list(dict.fromkeys(Path(p).resolve() for p in found if p))


def blender():
    if os.getenv('BLENDER_PATH'):
        return os.environ['BLENDER_PATH']
    if shutil.which('blender'):
        return shutil.which('blender')
    if os.getenv('ProgramFiles'):
        folder = Path(os.environ['ProgramFiles']) / 'Blender Foundation'
        choices = sorted(folder.glob('Blender */blender.exe'), reverse=True)
        if choices:
            return str(choices[0])
    return None


def git(root, *args, stdin=None):
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0')
    result = subprocess.run(['git', '-C', str(root), *args], input=stdin, capture_output=True,
                            env=env, timeout=90)
    require(not result.returncode, f'Git {args[0]} failed. Check the branch, remote and connectivity. '
            + re.sub(r'https?://[^/\s]*@', 'https://', result.stderr.decode(errors='replace').strip())[:500])
    return result.stdout.decode().rstrip('\n')


def identity(url):
    # Never persist credentials or workstation-specific file paths in the exchange.
    if re.match(r'^git@[^:]+:', url):
        url = 'ssh://' + url.replace(':', '/', 1)
    parts = urlsplit(url)
    if not parts.hostname:
        return 'local/' + fingerprint(str(Path(url.removeprefix('file://')).resolve()).encode())
    host = parts.hostname.lower()
    if parts.port:
        host += '-' + str(parts.port)
    project = parts.path.strip('/').removesuffix('.git')
    return host + '/' + (project.lower() if host == 'github.com' else project)


def git_state(root):
    status = git(root, 'status', '--porcelain=v2', '--branch', '--untracked-files=all').splitlines()
    headers = dict(line[2:].split(' ', 1) for line in status if line.startswith('# branch.'))
    branch = headers.get('branch.head', '').replace('(detached)', '')
    require(branch, 'Detached HEAD. Switch to the project branch first.')
    tracking = git(root, 'for-each-ref', '--format=%(upstream:remotename)%00%(upstream:remoteref)',
                   'refs/heads/' + branch).split('\0')
    require(len(tracking) == 2 and tracking[0] not in ('', '.') and tracking[1].startswith('refs/heads/'),
            'Configure an upstream remote branch before handing off.')
    remote, ref = tracking
    require('branch.ab' in headers, 'Tracking reference unavailable. Fetch and review the upstream branch.')
    ahead, behind = (abs(int(n)) for n in headers['branch.ab'].split())
    dirty = [line if line.startswith('? ') else line.split(' ', 8)[-1] for line in status
             if not line.startswith('# ')]
    return dict(branch=branch, commit=headers['branch.oid'],
                upstream=headers['branch.upstream'],
                project=identity(git(root, 'remote', 'get-url', remote)), remote=remote, ref=ref,
                ahead=ahead, behind=behind,
                dirty=dirty)


def clean(state):
    require(not state['dirty'], 'Review, commit and push source changes before switching computers:\n'
            + '\n'.join(state['dirty']))
    require(not state['ahead'], f"{state['ahead']} unpushed commit(s). Reconcile and push with Git first.")


def remote_head(root, state):
    rows = git(root, 'ls-remote', '--exit-code', '--refs', '--', state['remote'], state['ref']).splitlines()
    require(len(rows) == 1 and rows[0].endswith('\t' + state['ref']), 'Remote branch unavailable')
    return rows[0].split()[0]


def outside(a, b):
    return not (a.is_relative_to(b) or b.is_relative_to(a))


def local_path(value):
    path = Path(os.path.expandvars(str(value))).expanduser()
    require(path.is_absolute() and '..' not in path.parts, f'Use an absolute path without traversal: {path}')
    return safe(path).resolve()


class Settings:
    def __init__(self, root=ROOT, home=None, custom=None):
        self.root = root.resolve()
        self.accounts = accounts()
        base = Path(os.getenv('LOCALAPPDATA') or Path.home() / '.local/share')
        default = base / 'WinterCafe' / 'handoff' / fingerprint(str(self.root).casefold().encode())[:16]
        self.home = local_path(home or os.getenv('WINTERCAFE_HOME') or default)
        self.config = safe(self.home / 'settings.json')
        initial = load(self.config) if self.config.exists() else {}
        self.options = {**initial, **(custom or {})}
        get = self.options.get
        account = self.accounts[0] if self.accounts else None
        default_exchange = account / 'WinterCafe-Assets/Exchange' if account else None
        exchange = get('exchange', default_exchange)
        self.exchange = local_path(exchange) if exchange else None
        self.stage = local_path(get('stage', self.home / 'restores'))
        self.vault = local_path(get('vault', Path.home() / 'WinterCafe-Preservation'))
        self.milestones = local_path(get('milestones', self.exchange.parent / 'Milestones'
                                         if self.exchange else self.home / 'disabled'))
        self.computer = get('computer', os.getenv('COMPUTERNAME') or platform.node() or 'computer')
        require(STAMP.fullmatch(self.computer), 'Set a short computer identifier using --computer.')
        self.blender = get('blender') or blender()
        self.accepted = self.home / 'accepted.json'
        self.journal = self.home / 'pending.json'
        self.guard()
        for key in ('include', 'exclude', 'optional', 'conflictComputers'):
            patterns = get(key, [])
            require(isinstance(patterns, list) and all(isinstance(s, str) and s for s in patterns),
                    f'Expected an array of strings for {key}')

    def guard(self):
        worktree, gitdir, common = git(self.root, 'rev-parse', '--path-format=absolute',
                                      '--show-toplevel', '--git-dir', '--git-common-dir').splitlines()
        require(Path(worktree).resolve() == self.root, 'Use the Winter Cafe Git root.')
        local = [self.root, self.home, self.stage, self.vault, Path(gitdir).resolve(), Path(common).resolve()]
        for path in local:
            require(not any(path.is_relative_to(a) for a in self.accounts)
                    and not any(re.fullmatch(r'OneDrive(?: - .+)?', p, re.I) for p in path.parts),
                    f'Keep Git, live artwork, settings, staging and backups outside OneDrive: {path}')
            if self.exchange:
                require(outside(path, self.exchange) and outside(path, self.milestones),
                        'Exchange and Milestones must be separate from all local workspace paths.')
        require(all(outside(self.root, p) for p in (self.home, self.stage, self.vault))
                and outside(self.vault, self.stage) and self.stage != self.home,
                'Use separate local workspace, restore and backup directories.')
        if self.exchange:
            require(outside(self.exchange, self.milestones), 'Exchange must be separate from Milestones.')

    @contextlib.contextmanager
    def lock(self):
        self.home.mkdir(parents=True, exist_ok=True)
        with safe(self.home / 'operation.lock').open('a+b') as handle:
            try:
                if os.name == 'nt':
                    import msvcrt
                    handle.seek(0)
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise ValueError('Another handoff is active on this computer.') from exc
            yield

    def log(self, event, **details):
        with safe(self.home / 'activity.jsonl').open('a', encoding='utf8') as stream:
            stream.write(encode(dict(utc=utc(), event=event, **details)).decode())
