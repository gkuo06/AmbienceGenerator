"""Recoverable local installation. The accepted record is the commit point."""
import assets

from core import (HEX, available, child, copy, digest, load, require, safe, save, space,
                  uid, utc)
from assets import (check_destinations, compare, hash_of, protected, release_checks,
                    snapshot)
from exchange import object_path, unique


def logical(files, retained):
    # Removed/renamed originals remain on disk. Do not silently reintroduce them on the next send.
    return {n: item for n, item in files.items() if retained.get(n) != item['sha256']}


def plan(base, local, target, repair=False):
    diff = compare(base, local, target)
    install = [n for n in diff['remoteOnly'] if n in target]
    if repair:
        install.extend(n for n in diff['localOnly'] if n in diff['missing'])
    return diff, sorted(install)


def space_needed(local, target, install, conflicts):
    paths = set(install) | set(conflicts)
    stage = sum(target[n]['bytes'] for n in paths if n in target)
    before = sum(local[n]['bytes'] for n in paths if n in local)
    return stage + before, stage


def require_room(cfg, sizes):
    cfg.stage.mkdir(parents=True, exist_ok=True)
    stage, workspace = sizes
    if cfg.stage.stat().st_dev == cfg.root.stat().st_dev:
        require(space(cfg.stage) >= stage + workspace, 'Insufficient disk space for staging and installation')
    else:
        require(space(cfg.stage) >= stage and space(cfg.root) >= workspace, 'Insufficient disk space')


def stage(cfg, files, local, install, conflicts, hydrate):
    require_room(cfg, space_needed(local, files, install, conflicts))
    run = child(cfg.stage, uid())
    run.mkdir()
    materialize = set(install) | set(conflicts)
    # Read every unique object, even when the destination already has matching bytes.
    for sha, (example, size) in unique(files).items():
        p = object_path(cfg, sha)
        available(p, hydrate)
        require(p.stat().st_size == size and digest(p) == sha,
                f'Corrupted object hash for {example}. Restore a verified exchange copy.')
    for name in sorted(materialize):
        if name in files:
            sha = hash_of(files, name)
            copy(object_path(cfg, sha), child(run, 'incoming/' + name), sha)
        if name in local:
            copy(child(cfg.root, name), child(run, 'original/' + name), hash_of(local, name))
    save(run / 'plan.json', dict(install=install, conflicts=conflicts, createdUTC=utc()))
    return run


def current(cfg, name):
    p = child(cfg.root, name)
    return digest(p) if p.exists() else None


def finish(cfg, journal, state):
    save(child(cfg.stage, journal['run'] + '/' + state + '-' + uid() + '.json'), journal)
    cfg.journal.unlink()


def rollback(cfg):
    require(safe(cfg.journal).is_file(), 'No interrupted installation to recover.')
    journal = load(cfg.journal)
    require(journal['root'] == str(cfg.root) and journal['stage'] == str(cfg.stage),
            'Use the original checkout and restore directory for rollback.')
    run = child(cfg.stage, journal['run'])
    if safe(cfg.accepted).exists() and load(cfg.accepted).get('transaction') == journal['run']:
        finish(cfg, journal, 'committed')
        print('Installation already accepted. Run receive again to publish a missing receipt.')
        return
    assets.writers_idle(cfg)
    entries = journal['entries']
    check_destinations(cfg, entries)
    for name, item in entries.items():
        old, new = item['before'], item['after']
        require(HEX.fullmatch(new) and (old is None or HEX.fullmatch(old)), 'Invalid rollback record')
        require(current(cfg, name) in (new, old),
                f'Edited since interruption. Save {name} separately and reconcile with {run} first.')
        if old:
            require(digest(child(run, 'original/' + name)) == old, f'Corrupted rollback copy of {name}')
    for name, item in reversed(list(entries.items())):
        old, new = item['before'], item['after']
        if current(cfg, name) == old:
            continue
        require(current(cfg, name) == new, f'Destination changed during rollback: {name}')
        p = child(cfg.root, name)
        if old is None:
            # This path was created by this transaction. Preserve the staged bytes.
            require(digest(child(run, 'incoming/' + name)) == new, f'Missing staged original {name}')
            p.unlink()
        else:
            copy(child(run, 'original/' + name), p, old, replace=True,
                 before_commit=lambda: require(current(cfg, name) == new, f'Changed during rollback: {name}'))
        require(current(cfg, name) == old, f'Rollback verification failed for {name}')
    finish(cfg, journal, 'rolled-back')
    print('Asset installation rolled back. Staging and original copies remain at', run)


def apply_one(cfg, run, name, item):
    require(current(cfg, name) == item['before'], f'Local asset changed during receive: {name}')
    copy(child(run, 'incoming/' + name), child(cfg.root, name), item['after'],
         replace=item['before'] is not None,
         before_commit=lambda: require(current(cfg, name) == item['before'],
                                       f'Edited while copying. Check staging before rollback: {name}'))


def install_files(cfg, run, manifest, physical, install, retained):
    files = manifest['files']
    pins, _ = protected(cfg.root)
    entries = {}
    for name in install:
        old = hash_of(physical, name)
        require(not old or name not in pins, f'Protected artwork at {name}. Recover separately.')
        entries[name] = dict(before=old, after=hash_of(files, name))
    journal = dict(run=run.name, root=str(cfg.root), stage=str(cfg.stage), entries=entries,
                   target=manifest['id'])
    save(cfg.journal, journal)
    for name in sorted(entries):
        apply_one(cfg, run, name, entries[name])
    now, unknown, unreadable = snapshot(cfg)
    expected = {**physical, **{name: files[name] for name in install}}
    require(not unknown and not unreadable and assets.contents(now) == assets.contents(expected),
            'Workspace changed during receive. Review staging and run handoff:rollback.')
    issues = release_checks(cfg, now)
    require(not issues, f'Release verification failed: {issues}. Review and run handoff:rollback.')
    save(cfg.accepted, dict(manifest=manifest, retained=retained, transaction=run.name), replace=True)
    finish(cfg, journal, 'committed')
    return logical(now, retained)
