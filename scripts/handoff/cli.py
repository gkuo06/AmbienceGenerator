"""Winter Café cross-computer handoffs. Run via the npm scripts at the Git root."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import assets
import exchange as ex
import restore
from core import (ROOT, STAMP, Settings, child, clean, copy, digest, git, git_state,
                  inventory, load, preserve, remote_head, require, safe, save, space,
                  uid, utc)


def print_record(title, data):
    print(title, json.dumps(data, indent=2, ensure_ascii=False, default=str))


def initialize(cfg):
    require(not cfg.journal.exists(), 'Finish handoff:rollback before changing configuration.')
    require(cfg.exchange, 'No OneDrive account detected. Specify --exchange <absolute path>.')
    options = {**cfg.options, 'exchange': str(cfg.exchange), 'computer': cfg.computer}
    if cfg.config.exists() and cfg.accepted.exists():
        prior = load(cfg.config)
        require(Path(prior['exchange']).resolve() == cfg.exchange,
                'Accepted history is tied to this exchange. Use a separate WINTERCAFE_HOME for another.')
    save(cfg.config, options, replace=True)
    print('Local settings saved at', cfg.config)
    print('No exchange files created. Inspect handoff:status before sending or receiving.')


def doctor(cfg):
    print_record('Workstation', dict(root=cfg.root, computer=cfg.computer, profile=Path.home(),
                 accounts=cfg.accounts, exchange=cfg.exchange, milestones=cfg.milestones,
                 settings=cfg.config, initialized=cfg.config.is_file(), stage=cfg.stage,
                 vault=cfg.vault, python=sys.executable, pythonVersion=sys.version.split()[0],
                 blender=cfg.blender, blenderVersion=version(cfg), git=git_state(cfg.root)))


def version(cfg):
    return (preserve.version([cfg.blender, '--version']) if cfg.blender else None) or 'unavailable'


def scan(cfg):
    files, uncovered, unavailable = assets.snapshot(cfg)
    require(not uncovered, f'Review uncovered ignored assets. Set include/exclude rules: {uncovered}')
    require(not unavailable, f'Unavailable local files or placeholders: {unavailable}')
    return files


def verify_workspace(cfg, files):
    issues = assets.release_checks(cfg, files)
    require(not issues, 'Restore the approved inputs before continuing:\n' + '\n'.join(issues))


def check_config(cfg):
    require(cfg.config.is_file() and cfg.exchange,
            'Run npm run handoff:init first. No exchange has been activated.')


def check_git(cfg, state):
    clean(state)
    require(not state['behind'], f"Git is {state['behind']} commit(s) behind {state['upstream']}. "
            'Review and fast-forward the source first.')
    require(remote_head(cfg.root, state) == state['commit'],
            'Git revision mismatch. The actual upstream tip differs from HEAD. Fetch and review it.')


def entry_id(item):
    return item['id'] if item else None


def state_check(cfg, state, before):
    require(git_state(cfg.root) == state, 'Git changed while preparing the handoff. Retry.')
    require(scan(cfg) == before, 'Artistic files changed while preparing the handoff. Close writers and retry.')
    assets.writers_idle(cfg)


def send(cfg, args):
    check_config(cfg)
    state = git_state(cfg.root)
    print_record('Git', state)
    check_git(cfg, state)
    base, retained = ex.accepted(cfg, state)
    draft = ex.pending_send(cfg, state)
    latest = ex.discover(cfg, state, base, resume_id=entry_id(draft))
    require(base == latest, 'Incoming handoff pending. Run handoff:receive before publishing.')
    require(base or args.baseline, 'Empty history. Confirm the first sender with send --baseline after checking sync.')
    if base:
        git(cfg.root, 'merge-base', '--is-ancestor', base['commit'], state['commit'])
    assets.writers_idle(cfg)
    physical = scan(cfg)
    verify_workspace(cfg, physical)
    files = {name: dict(item) for name, item in restore.logical(physical, retained).items()}
    ex.check_payload(cfg, files)
    previous = base['files'] if base else {}
    for name in previous.keys() & files.keys():
        if 'optional' not in cfg.options:
            files[name]['classification'] = previous[name]['classification']
        if files[name]['sha256'] == previous[name]['sha256']:
            files[name]['provenance'] = previous[name]['provenance']
    milestone = args.milestone or cfg.options.get('milestone') or (
        base['milestone'] if base else assets.protected(cfg.root)[1])
    require(STAMP.fullmatch(milestone), 'Invalid milestone label')
    changes = assets.delta(previous, files)
    info = ex.inspect_objects(cfg, files)
    available = space(cfg.exchange)
    print_record('Outgoing plan', dict(parent=entry_id(base), files=len(files), objects=len(ex.unique(files)),
                 **changes, transferBytes=info['missingBytes'], freeBytes=available,
                 placeholders=info['placeholders'], corrupt=info['corrupt']))
    require(available >= info['missingBytes'], 'Insufficient disk space on the exchange volume.')
    require(not info['placeholders'] and not info['corrupt'], 'Resolve unavailable objects before sending.')
    if draft:
        require(draft['parent'] == entry_id(base) and draft['commit'] == state['commit']
                and draft['milestone'] == milestone and draft['files'] == files,
                'The unfinished publication differs from this workspace. Preserve changes separately '
                'and restore the draft inputs or reconcile into a new exchange.')
        print('Resuming interrupted publication', draft['id'])
    if args.dry_run:
        print('Dry run complete. No handoff written.')
        return
    if base and previous == files and base['commit'] == state['commit'] and base['milestone'] == milestone:
        ex.ready_objects(ex.inspect_objects(cfg, files, verify=True))
        print('No changes. Reusing verified handoff', base['id'])
        return
    manifest = draft or ex.make_manifest(cfg, state, files, entry_id(base), milestone, version(cfg))
    ex.validate(manifest, state['project'], state['branch'], manifest['id'])
    for folder in ('Objects', 'Manifests', 'Handoffs', 'Receipts'):
        child(cfg.exchange, folder).mkdir(parents=True, exist_ok=True)
    ex.prepare_objects(cfg, files)
    state_check(cfg, state, physical)
    check_git(cfg, state)
    ex.matches_tip(cfg, state, base, latest, resume_id=entry_id(draft))
    ex.publish_handoff(cfg, manifest, resume=bool(draft))
    save(cfg.accepted, dict(manifest=manifest, retained=retained), replace=True)
    cfg.log('prepared', handoff=manifest['id'], transferredBytes=info['missingBytes'])
    print('Local preparation completed.', manifest['id'])
    print('OneDrive sync pending or unknown. Check OneDrive activity and wait for the other computer to '
          'receive and verify. Check handoff:status for its receipt.')


def fast_forward(cfg, state, target, explicit, dry_run):
    if state['commit'] == target:
        return state
    require(explicit, 'Git revision mismatch. Review the source and use receive --ff-only to allow a fast-forward.')
    require(remote_head(cfg.root, state) == target,
            'Git revision mismatch. Upstream tip must equal the incoming handoff commit.')
    print('Requested fast-forward', state['commit'], 'to', target)
    if dry_run:
        print('Dry run. Ancestry and target checkout will be checked after fetching.')
        return state
    git(cfg.root, 'fetch', '--no-tags', '--', state['remote'], state['ref'])
    require(git(cfg.root, 'rev-parse', 'FETCH_HEAD') == target, 'Remote moved. Review and retry.')
    git(cfg.root, 'merge-base', '--is-ancestor', state['commit'], target)
    clean(git_state(cfg.root))
    git(cfg.root, 'merge', '--ff-only', '--no-overwrite-ignore', target)
    new = git_state(cfg.root)
    clean(new)
    require(new['commit'] == target, 'Unexpected fast-forward result. Review before retrying.')
    return new


def receive(cfg, args):
    check_config(cfg)
    state = git_state(cfg.root)
    print_record('Git', state)
    clean(state)
    base, retained = ex.accepted(cfg, state)
    hydrate = args.hydrate and not args.dry_run
    target = ex.discover(cfg, state, base, hydrate)
    require(target, 'No completed handoff visible. Confirm the account and wait for OneDrive.')
    files = target['files']
    ex.check_payload(cfg, files)
    assets.writers_idle(cfg)
    physical = scan(cfg)
    local = restore.logical(physical, retained)
    before = base['files'] if base else {}
    diff, install = restore.plan(before, local, files, args.restore_missing)
    # A retained file may have reappeared under its former name.
    for name in install.copy():
        if name in physical and name not in local:
            install.remove(name)
            if physical[name]['sha256'] != files[name]['sha256']:
                diff['conflicts'].append(name)
    conflicts = diff['conflicts']
    info = ex.inspect_objects(cfg, files, hydrate=hydrate)
    sizes = restore.space_needed(physical, files, install, conflicts)
    print_record('Incoming plan', dict(id=target['id'], source=target['computer'], commit=target['commit'],
                 changes=assets.delta(before, files), install=install, conflicts=conflicts,
                 localOnly=diff['localOnly'], identical=diff['identical'], missing=diff['missing'],
                 objects=info, stagingBytes=sizes[0], additionalWorkspaceBytes=sizes[1],
                 freeStageBytes=space(cfg.stage), freeWorkspaceBytes=space(cfg.root)))
    ex.ready_objects(info)
    explicit = args.ff_only or cfg.options.get('fastForward', False) is True
    if args.dry_run:
        fast_forward(cfg, state, target['commit'], explicit, True)
        require(not conflicts, 'Conflicting edits. Run receive to preserve both versions for review.')
        print('Dry run complete. No checkout or asset writes. Full SHA-256 checks run on receive.')
        return
    if state['commit'] != target['commit']:
        require(explicit, 'Git revision mismatch. Review source and opt in with --ff-only.')
    run = restore.stage(cfg, files, physical, install, conflicts, hydrate)
    if args.resolve and not conflicts:
        raise ValueError('No current conflict. Review status and retry without --resolve.')
    if conflicts:
        print('Both versions preserved where present in', run, '(original and incoming).')
        require(args.resolve and args.handoff == target['id'],
                'Review these files. Save a new named edition, then retry receive with '
                '--resolve local or --resolve incoming and --handoff ' + target['id'])
        if args.resolve == 'incoming':
            require(all(n in files for n in conflicts), 'Incoming deletion cannot remove local work. '
                    'Move the local file to a new edition yourself and retry.')
            install.extend(conflicts)
    if args.handoff:
        require(args.handoff == target['id'], 'Incoming handoff changed. Review conflicts again.')
    pins, _ = assets.protected(cfg.root)
    for name, sha in pins.items():
        require(name not in physical or physical[name]['sha256'] == sha,
                f'Protected artwork differs at {name}. Save the local edition separately before recovery.')
    missing = [n for n in diff['missing'] if n not in install and files[n]['classification'] == 'required']
    require(not missing, f'Required files absent locally: {missing}. Use --restore-missing to recover them.')
    state_check(cfg, state, physical)
    ex.matches_tip(cfg, state, base, target)
    new = fast_forward(cfg, state, target['commit'], explicit, False)
    if new != state:
        ex.check_payload(cfg, files)
        state_check(cfg, new, physical)
    verify_workspace(cfg, files)
    retained = {n: sha for n, sha in retained.items()
                if n not in files and assets.hash_of(physical, n) == sha}
    for name in diff['deleted']:
        if name in physical and assets.hash_of(before, name) == assets.hash_of(physical, name):
            retained[name] = physical[name]['sha256']
    now = restore.install_files(cfg, run, target, physical, install, retained)
    ex.receipt(cfg, target, now)
    cfg.log('accepted', handoff=target['id'], stage=str(run), retained=sorted(retained))
    print('Verified and accepted', target['id'], 'on', cfg.computer)
    print('Recovery copies and installation record at', run)
    if retained:
        print('Removed or renamed originals retained on disk and excluded from resend:', sorted(retained))


def status(cfg):
    state = git_state(cfg.root)
    print_record('Workstation', dict(computer=cfg.computer, root=cfg.root, git=state,
                 exchange=cfg.exchange, initialized=cfg.config.exists(), recoveryPending=cfg.journal.exists()))
    base, retained = ex.accepted(cfg, state)
    physical, uncovered, unavailable = assets.snapshot(cfg, quick=True)
    local = restore.logical(physical, retained)
    last = base['files'] if base else {}
    pins, _ = assets.protected(cfg.root)
    broken = sorted(n for n, sha in pins.items() if assets.hash_of(physical, n) != sha)
    print_record('Local artwork', dict(accepted=entry_id(base), paths=len(local),
                 bytes=sum(i['bytes'] for i in local.values()), uniqueObjects=len(ex.unique(local)),
                 uniqueBytes=sum(size for _, size in ex.unique(local).values()),
                 changes=assets.delta(last, local), retained=sorted(retained),
                 missingOrChangedApproved=broken, uncovered=uncovered, unreadable=unavailable))
    if not cfg.config.exists():
        print('Exchange inactive. Run handoff:init on this computer. Readiness is unconfirmed.')
        return
    head = ex.discover(cfg, state, base)
    incoming = head['files'] if head else {}
    if head:
        ex.check_payload(cfg, incoming)
    diff, install = restore.plan(last, local, incoming)
    info = ex.inspect_objects(cfg, incoming)
    outgoing = ex.inspect_objects(cfg, local)
    ready = not (state['dirty'] or state['ahead'] or state['behind'] or uncovered or unavailable or broken
                 or cfg.journal.exists() or head != base or not base or diff['missing'] or diff['conflicts']
                 or info['missing'] or info['placeholders'] or info['corrupt']
                 or head and state['commit'] != head['commit'])
    print_record('Exchange status', dict(latest=entry_id(head), latestCommit=head and head['commit'],
                 incoming=assets.delta(last, incoming), conflicts=diff['conflicts'], missing=diff['missing'],
                 incomingObjects=info, pendingSendBytes=outgoing['missingBytes'],
                 pendingRestoreBytes=sum(incoming[n]['bytes'] for n in install),
                 verifiedReceivingComputers=ex.receipts(cfg, head), readyForDevelopment=ready))
    print('Status uses cached Git tracking and local OneDrive visibility. Cloud completion is unknown. '
          'Use verify for full hashes.')


def verify(cfg, deep):
    files = scan(cfg)
    verify_workspace(cfg, files)
    if cfg.config.exists():
        state = git_state(cfg.root)
        base, retained = ex.accepted(cfg, state)
        latest = ex.discover(cfg, state, base)
        require(base == latest, 'Incoming handoff pending. Run receive.')
        if base:
            require(base['commit'] == state['commit'], 'Git revision differs from the accepted handoff.')
            ex.check_payload(cfg, base['files'])
            ex.ready_objects(ex.inspect_objects(cfg, base['files'], verify=True))
            changes = assets.delta(base['files'], restore.logical(files, retained))
            require(not any(changes.values()), f'Local artwork differs from accepted manifest: {changes}')
    print('Verified', len(files), 'local artistic files and pinned release checks.')
    if not cfg.config.exists():
        print('Exchange inactive. This check covers local files only.')
    if deep:
        require(cfg.blender, 'Set BLENDER_PATH to the Blender executable.')
        subprocess.run([sys.executable, '-B', cfg.root / 'blender/phase2b3b/transfer.py', 'check'],
                       check=True, cwd=cfg.root)
        result = child(cfg.home, 'checks/' + uid() + '.json')
        result.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([cfg.blender, '-b', '-t', '4', '--factory-startup', '--disable-autoexec',
                        '--python-exit-code', '1', '-P', cfg.root / 'scripts/preservation/check_blender.py',
                        '--', '--result', result], check=True, cwd=cfg.home)
        report = load(result)
        checked = {report['master']: len(report['decoded'])}
        if 'espresso' in report:
            checked[report['espresso']['master']] = report['espresso']['decoded']
        print('Deep check passed. Packed images by edition', checked, 'Record at', result)


def backup(cfg, args):
    assets.writers_idle(cfg)
    files = scan(cfg)
    verify_workspace(cfg, files)

    def inspect(manifest):
        members = {r['path'] for r in manifest['files']}
        require(not set(files) - members, 'Backup omits inventory entries. Check the preservation rules.')
        for name in members:
            child(cfg.root, name)
            require(not any(assets.BLOCK.search(part) for part in name.split('/')),
                    f'Unexpected conflict or private file in preservation selection: {name}')
        require(space(cfg.vault) > sum(f['bytes'] for f in manifest['files']) + 1048576,
                'Insufficient disk space for full backup.')

    label = args.milestone or cfg.options.get('milestone') or assets.protected(cfg.root)[1]
    folder = preserve.create(cfg.root, cfg.vault, label, additional=set(files), check_paths=inspect)
    data, _ = preserve.index(folder, full=True)
    preserve.check_archive(folder, data)
    pin = preserve.receipt(folder)[preserve.ZIP]
    print('Verified independent package', folder, 'SHA-256', pin)
    if args.to_milestones:
        check_config(cfg)
        dest = child(cfg.milestones, folder.name)
        dest.mkdir(parents=True, exist_ok=False)
        for name in preserve.COMPONENTS:
            copy(folder / name, dest / name, digest(folder / name))
        # Recheck destination bytes before publishing its completion receipt.
        preserve.check_archive(dest, data)
        copy(folder / preserve.RECEIPT, dest / preserve.RECEIPT, digest(folder / preserve.RECEIPT))
        preserve.index(dest, full=True, pinned=pin)
        print('Local Milestones copy verified. OneDrive synchronization pending or unknown.', dest)


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest='action', required=True)
    setup = commands.add_parser('init')
    for name in ('exchange', 'stage', 'vault', 'milestones', 'blender', 'computer', 'milestone'):
        setup.add_argument('--' + name)
    for name in ('include', 'exclude', 'optional'):
        setup.add_argument('--' + name, action='append')
    setup.add_argument('--conflict-computer', action='append', dest='conflictComputers')
    setup.add_argument('--fast-forward', dest='fastForward', action=argparse.BooleanOptionalAction, default=None)
    for name in ('doctor', 'status', 'rollback'):
        commands.add_parser(name)
    check = commands.add_parser('verify')
    check.add_argument('--deep', action='store_true')
    outgoing = commands.add_parser('send')
    outgoing.add_argument('--dry-run', action='store_true')
    outgoing.add_argument('--baseline', action='store_true')
    outgoing.add_argument('--milestone')
    incoming = commands.add_parser('receive')
    incoming.add_argument('--dry-run', action='store_true')
    incoming.add_argument('--ff-only', action='store_true')
    incoming.add_argument('--hydrate', action='store_true')
    incoming.add_argument('--restore-missing', action='store_true')
    incoming.add_argument('--resolve', choices=['local', 'incoming'])
    incoming.add_argument('--handoff')
    full = commands.add_parser('backup')
    full.add_argument('--milestone')
    full.add_argument('--to-milestones', action='store_true')
    return p


def execute(args, root=ROOT, home=None):
    action = args.action
    custom = {k: v for k, v in vars(args).items() if k != 'action' and v is not None}
    cfg = Settings(root, home, custom if action == 'init' else None)
    if action == 'doctor':
        doctor(cfg)
        return
    with cfg.lock():
        try:
            if action != 'rollback' and action != 'status':
                require(not safe(cfg.journal).exists(), 'Interrupted receive detected. Run npm run handoff:rollback.')
            if action == 'init':
                initialize(cfg)
            elif action == 'status':
                try:
                    status(cfg)
                except (OSError, ValueError, TypeError, KeyError):
                    print('Workspace readiness unconfirmed. Resolve the reported problem and retry.')
                    raise
            elif action == 'verify':
                verify(cfg, args.deep)
            elif action == 'rollback':
                restore.rollback(cfg)
            elif action == 'send':
                send(cfg, args)
            elif action == 'receive':
                receive(cfg, args)
            else:
                backup(cfg, args)
            cfg.log(action, outcome='ok', dryRun=getattr(args, 'dry_run', False))
        except Exception as exc:
            cfg.log(action, outcome='failed', error=str(exc))
            raise


if __name__ == '__main__':
    try:
        execute(parser().parse_args())
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError) as exc:
        sys.exit(f'Handoff stopped. {exc}')
