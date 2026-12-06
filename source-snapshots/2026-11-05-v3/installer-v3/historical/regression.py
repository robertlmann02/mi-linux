#!/usr/bin/env python3
"""Offline fixture tests only. Never runs d-i, target binaries, host APT or network."""
from pathlib import Path
import subprocess, shutil, json, hashlib, re, os
W=Path(__file__).resolve().parent
P=Path('/build/mi-linux/private-di-feasibility-20261105/integration-review-20261105')
OLD=Path('/build/mi-linux/private-di-feasibility-20261105/pool-recovery-20261105')
RESULTS=[]
F=W/'fixtures'; F.mkdir(exist_ok=True)
def record(name,rc,expected,stdout='',stderr='',scope='isolated fixture'):
    ok=rc in expected
    RESULTS.append(dict(name=name,returncode=rc,expected=expected,passed=ok,stdout=stdout,stderr=stderr,scope=scope))
    (W/'results.json').write_text(json.dumps(RESULTS,indent=2)+'\n')
    assert ok,(name,rc,expected,stderr)
def fixture(name):
    d=F/name
    if d.exists(): shutil.rmtree(d)
    d.mkdir(); shutil.copytree(W/'bundle',d/'target');subprocess.run([str(W/'busybox'),'sh',str(W/'fixture-cache-validator.sh'),'init',str(W/'bundle'),str(d/'bundle')],check=True)
    arch=d/'target/var/lib/dpkg/arch';arch.parent.mkdir(parents=True);arch.write_text('amd64\ni386\n')
    return d
def invoke(d,helper='verify-founder-sources.sh',phase='copied'):
    return subprocess.run(['sh',str(W/helper),str(d/'target'),str(d/'bundle'),phase,str(d/'state')],text=True,capture_output=True,timeout=10)
def case(name,mutate=lambda d:None,expected=[0],helper='verify-founder-sources.sh',phase='copied',state=None):
    d=fixture(name);mutate(d)
    if state is not None:(d/'state').write_text(state+'\n')
    before={str(x.relative_to(d/'target')):hashlib.sha256(x.read_bytes()).hexdigest() for x in (d/'target').rglob('*') if x.is_file()}
    r=invoke(d,helper,phase);record(name,r.returncode,expected,r.stdout,r.stderr)
    after={str(x.relative_to(d/'target')):hashlib.sha256(x.read_bytes()).hexdigest() for x in (d/'target').rglob('*') if x.is_file()}
    assert before==after,'helper wrote target'
def put(d,path,text):
    q=d/'target'/path;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(text)
def alias(d,rel,to):
    q=d/'target'/rel;q.unlink();q.symlink_to(to)
case('genuine-policy')
case('moving-source',lambda d:put(d,'etc/apt/sources.list.d/evil.list','deb https://deb.debian.org/debian unstable main\n'),[68])
case('moving-deb822',lambda d:put(d,'etc/apt/sources.list.d/debian.sources',(d/'target/etc/apt/sources.list.d/debian.sources').read_text().replace('20260401','20261001')),[68,70])
case('tampered-bundle',lambda d:(d/'bundle/etc/apt/sources.list.d/debian.sources').write_text('evil'),[67])
case('tampered-manifest',lambda d:(d/'bundle/SHA256SUMS').write_text('evil'),[66])
case('unknown-key',lambda d:put(d,'usr/share/keyrings/evil.gpg','evil'),[68])
case('unknown-trust',lambda d:put(d,'etc/apt/trusted.gpg.d/evil.asc','evil'),[68])
case('unknown-preferences',lambda d:put(d,'etc/apt/preferences.d/evil','Package: *\nPin-Priority: 9999\n'),[68])
case('insecure-config',lambda d:put(d,'etc/apt/apt.conf.d/00trustcdrom','APT::Authentication::TrustCDROM "true";\n'),[68])
case('generated-top-list',lambda d:put(d,'etc/apt/sources.list','deb cdrom:evil forky main\n'),[69])
case('unexpected-empty-top-list',lambda d:put(d,'etc/apt/sources.list',''),[69])
case('missing-policy',lambda d:(d/'target/etc/apt/preferences.d/mi-linux-origins').unlink(),[70])
case('architecture-missing',lambda d:(d/'target/var/lib/dpkg/arch').unlink(),[74])
case('architecture-native-only',lambda d:put(d,'var/lib/dpkg/arch','amd64\n'),[74])
case('architecture-extra',lambda d:put(d,'var/lib/dpkg/arch','amd64\ni386\narm64\n'),[74])
case('legit-public-key-alias',lambda d:alias(d,'usr/share/keyrings/debian-archive-keyring.gpg','debian-archive-keyring.pgp'))
case('absolute-policy-symlink',lambda d:alias(d,'etc/apt/sources.list.d/debian.sources',str(d/'bundle/etc/apt/sources.list.d/debian.sources')),[73])
case('relative-policy-escape',lambda d:alias(d,'etc/apt/sources.list.d/debian.sources','../../../../bundle/etc/apt/sources.list.d/debian.sources'),[73])
case('absolute-key-escape',lambda d:alias(d,'usr/share/keyrings/debian-archive-keyring.gpg',str(d/'bundle/usr/share/keyrings/debian-archive-keyring.gpg')),[73])
case('broken-key-alias',lambda d:alias(d,'usr/share/keyrings/debian-archive-keyring.gpg','missing'),[70])
case('state-symlink',lambda d:(d/'state').symlink_to(d/'target/var/lib/dpkg/arch'),[73])
case('transient-recommends',lambda d:put(d,'etc/apt/apt.conf.d/00InstallRecommends','APT::Install-Recommends "false";\n'))
case('transient-sudo',lambda d:put(d,'etc/apt/apt.conf.d/00aptitude','Aptitude::Get-Root-Command "sudo:/usr/bin/sudo";\n'))
case('transient-trust-injection',lambda d:put(d,'etc/apt/apt.conf.d/00InstallRecommends','APT::Install-Recommends "false"; APT::Get::AllowUnauthenticated "true";\n'),[72])
for phase,state,rc in [('base-apt',None,71),('final','copied',71),('final','base-apt',71),('apt-setup','copied',71),('copied','final',71),('base-apt','copied',0),('apt-setup','base-apt',0),('final','apt-setup',0),('final','final',0)]:
    case('phase-'+phase+'-'+str(state),phase=phase,state=state,expected=[rc])
# These are reproduced original defects, not failures of the corrected proposal.
case('ORIGINAL-accepts-extra-architecture',lambda d:put(d,'var/lib/dpkg/arch','amd64\ni386\narm64\n'),helper='original-helper.sh')
case('ORIGINAL-accepts-unknown-public-key',lambda d:put(d,'usr/share/keyrings/evil.gpg','evil'),helper='original-helper.sh')
case('ORIGINAL-accepts-absolute-policy-alias',lambda d:alias(d,'etc/apt/sources.list.d/debian.sources',str(d/'bundle/etc/apt/sources.list.d/debian.sources')),helper='original-helper.sh')
# Real installed APT parsers, but read-only/no-network/empty private state.
d=fixture('apt-parser');a=d/'apt.conf';
for q in ['state/lists/partial','cache/archives/partial','log']:(d/q).mkdir(parents=True)
a.write_text(f'''Dir::Etc::main "{d}/empty-main";
Dir::Etc::parts "{d}/target/etc/apt/apt.conf.d";
Dir::Etc::sourcelist "{d}/target/etc/apt/sources.list";
Dir::Etc::sourceparts "{d}/target/etc/apt/sources.list.d";
Dir::Etc::preferences "{d}/target/etc/apt/preferences";
Dir::Etc::preferencesparts "{d}/target/etc/apt/preferences.d";
Dir::State "{d}/state";
Dir::State::status "{d}/status";
Dir::Cache "{d}/cache";
Dir::Log "{d}/log";
APT::Architecture "amd64";
APT::Architectures {{ "amd64"; "i386"; }};
Debug::NoLocking "true";
''')
(d/'status').write_text('');env=dict(os.environ,APT_CONFIG=str(a),LC_ALL='C')
for exe,args in [('apt-config',['dump']),('apt-cache',['policy']),('apt-get',['indextargets','--no-release-info'])]:
    r=subprocess.run([exe,'-c',str(a)]+args,env=env,text=True,capture_output=True,timeout=20)
    record('real-isolated-'+exe,r.returncode,[0],r.stdout,r.stderr,'real installed APT parser; no update/download/transaction')
# Extract exact stock shell function bodies, never source executable entrypoints.
def function(s,name):
    m=re.search(r'^'+re.escape(name)+r'\s*\(\)\s*\{.*?^}',s,re.M|re.S);assert m,name
    return m.group(0)+'\n'
lib=(W/'replacement/usr/lib/base-installer/library.sh').read_text()
runner=function(lib,'waypoint')+function(lib,'run_waypoints')
live=(W/'replacement/var/lib/dpkg/info/live-installer.postinst').read_text()
registration=live[live.index('waypoint 1\tcheck_target'):live.index('\n# mount /dev')]
registration=registration.replace('/usr/lib/mi-founder-source-cache',':') # explicit cache-init unit boundary; tested separately
# Only absolute test-bound paths and marker check are rebound. APT/copy/db are explicit stubs.
for marker,fail in [(True,False),(True,True),(False,False)]:
    d=fixture('runner-'+str(marker)+'-'+str(fail));mark=d/'marker'
    if marker:mark.touch()
    helper=d/'stub-helper';helper.write_text('#!/bin/sh\necho "verify:$3" >> "'+str(d/'trace')+'"\nexit '+('70' if fail else '0')+'\n');helper.chmod(0o755)
    reg=registration.replace('/target',str(d/'target')).replace('/usr/lib/mi-founder-sources-enabled',str(mark)).replace('/usr/lib/mi-founder-sources',str(helper))
    stub='set -e\nWAYPOINTS=\nNUM_STEPS=0\nPB_POSITION=0\ndb_progress () { :; }\n'
    for name in ['check_target','get_mirror_info','install_live_system','pre_install_hooks','configure_apt_preferences','configure_apt','apt_update','post_install_hooks','install_extra','final_apt_preferences','cleanup']:
        stub+=name+' () { echo '+name+' >> "'+str(d/'trace')+'"; }\n'
    script=d/'runner.sh';script.write_text(stub+runner+reg)
    r=subprocess.run(['sh',str(script)],text=True,capture_output=True);trace=(d/'trace').read_text()
    record('exact-waypoint-runner-'+str(marker)+'-'+str(fail),r.returncode,[1] if fail else [0],trace,r.stderr,'exact runner/registration; explicit stubbed runtime boundaries')
    if fail:assert 'apt_update' not in trace and 'pre_install_hooks' not in trace
    elif marker:assert trace.index('verify:base-apt')<trace.index('apt_update') and '\nconfigure_apt\n' not in trace
    else:assert 'verify:' not in trace and 'configure_apt\n' in trace
# Exact stock prehook removes absent top list harmlessly; generated file is not restored.
d=fixture('prehook');fun=function(lib,'pre_install_hooks').replace('/usr/lib/base-installer.d',str(d/'no-hooks'))
r=subprocess.run(['sh','-ec','APT_SOURCES="$1"; '+fun+'\npre_install_hooks','sh',str(d/'target/etc/apt/sources.list')],capture_output=True,text=True)
record('stock-prehook-canonical-top-absence',r.returncode,[0],r.stdout,r.stderr)
assert not (d/'target/etc/apt/sources.list').exists()
# Exact finish dispatcher: two real helper calls, and exit10 stops the dispatcher.
finish=(P/'controls/finish-install_2.124_all.udeb/postinst').read_text()
for tamper in [False,True]:
    d=fixture('finish-'+str(tamper));hooks=d/'hooks';hooks.mkdir();(d/'state').write_text('apt-setup\n'); (d/'target/etc/apt/sources.list').touch(mode=0o644)
    for name in ['05mi-founder-sources','94zz-mi-founder-sources']:
        s=(W/'replacement/usr/lib/finish-install.d'/name).read_text()
        s=s.replace('[ -e /usr/lib/mi-founder-sources-enabled ] || exit 0',': # marked fixture')
        s=s.replace('/usr/lib/mi-founder-sources',str(W/'verify-founder-sources.sh')).replace('/target',str(d/'target')).replace('/run/mi-founder-sources',str(d/'bundle')).replace('/run/mi-founder-source-phase',str(d/'state'))
        # Invoke using sh because patch application alone does not set execute bits.
        s=s.replace(str(W/'verify-founder-sources.sh'),'sh '+str(W/'verify-founder-sources.sh'))
        q=hooks/name;q.write_text(s);q.chmod(0o755)
    if tamper:
        q=hooks/'10fixture-tamper';q.write_text('#!/bin/sh\necho evil > "'+str(d/'target/etc/apt/sources.list.d/evil.list')+'"\n');q.chmod(0o755)
    q=hooks/'95fixture-unmount-sentinel';q.write_text('#!/bin/sh\ntouch "'+str(d/'UNMOUNT')+'"\n');q.chmod(0o755)
    stubbin=d/'bin';stubbin.mkdir()
    logstub=stubbin/'log-output';logstub.write_text('#!/bin/sh\nshift 2\n"$@"\n');logstub.chmod(0o755)
    boundary='PATH="'+str(stubbin)+':$PATH"; export PATH; db_progress () { :; }; db_subst () { :; }; logger () { :; };\n'
    s=finish.replace('. /usr/share/debconf/confmodule',boundary).replace('/usr/lib/finish-install.d',str(hooks))
    script=d/'dispatch.sh';script.write_text(s)
    r=subprocess.run(['sh',str(script)],text=True,capture_output=True)
    record('exact-finish-dispatcher-'+str(tamper),r.returncode,[10] if tamper else [0],r.stdout,r.stderr,'exact dispatcher/guards/helper, stub log/debconf only; fixture tamper')
    assert (d/'UNMOUNT').exists()!=tamper
    assert (d/'state').read_text()=='final\n'


# Exact preference functions preserve all unrelated dpkg/recommends behavior.
stocklib=(W/'originals/usr/lib/base-installer/library.sh').read_text()
for marker in [False,True]:
 for insecure in [False,True]:
    d=fixture('preferences-'+str(marker)+'-'+str(insecure));mark=d/'marker'
    if marker:mark.touch()
    fun=function(lib,'configure_apt_preferences').replace('/usr/lib/mi-founder-sources-enabled',str(mark))
    stockfun=function(stocklib,'configure_apt_preferences')
    maps=[]
    for label,body in [('stock',stockfun),('proposed',fun)]:
        apt=d/label/'apt';dpkg=d/label/'dpkg';apt.mkdir(parents=True);dpkg.mkdir()
        script='set -e\nAPT_CONFDIR="$1"; DPKG_CONFDIR="$2"; PROTOCOL=https\ndb_get () { RET='+('true' if insecure else 'false')+'; return 0; }\n'+body+'\nconfigure_apt_preferences\n'
        r=subprocess.run(['sh','-c',script,'sh',str(apt),str(dpkg)],text=True,capture_output=True)
        record('preferences-'+str(marker)+'-'+str(insecure)+'-'+label,r.returncode,[0],r.stdout,r.stderr,'exact configure_apt_preferences; debconf response explicit fixture')
        maps.append({str(x.relative_to(d/label)):x.read_text() for x in (d/label).rglob('*') if x.is_file()})
    if not marker:assert maps[0]==maps[1]
    else:
        assert maps[1]=={'apt/00InstallRecommends':'APT::Install-Recommends "false";\n','dpkg/force-unsafe-io':'force-unsafe-io\n'}
# Actual apt-setup dispatch with only path/debconf/helper boundaries rebound.
setup=(W/'replacement/usr/bin/apt-setup').read_text()
for fail in [False,True]:
    d=fixture('apt-setup-entry-'+str(fail));(d/'state').write_text(('copied' if fail else 'base-apt')+'\n')
    s=setup.replace('. /usr/share/debconf/confmodule',': # explicit fixture debconf boundary')
    s=s.replace('[ -e /usr/lib/mi-founder-sources-enabled ]','[ -d "'+str(d)+'" ]')
    s=s.replace('/usr/lib/mi-founder-sources','sh '+str(W/'verify-founder-sources.sh')).replace('/target',str(d/'target')).replace('/run/mi-founder-sources',str(d/'bundle')).replace('/run/mi-founder-source-phase',str(d/'state'))
    q=d/'setup.sh';q.write_text(s)
    stubbin=d/'bin';stubbin.mkdir();stub=stubbin/'log-output';stub.write_text('#!/bin/sh\nexit 99\n');stub.chmod(0o755)
    r=subprocess.run(['sh',str(q),'--log-output',str(d/'target')],env=dict(os.environ,PATH=str(stubbin)+':'+os.environ['PATH']),text=True,capture_output=True)
    record('exact-apt-setup-entry-'+str(fail),r.returncode,[1] if fail else [0],r.stdout,r.stderr,'exact script with explicit fixture path/debconf boundaries; no generators executed')
    assert (d/'state').read_text()==(('copied' if fail else 'apt-setup')+'\n')
# A failed base verifier also stops the exact runner BEFORE first apt_update.
d=fixture('base-guard-stop');mark=d/'marker';mark.touch()
helper=d/'stub-helper';helper.write_text('#!/bin/sh\necho "verify:$3" >> "'+str(d/'trace')+'"\n[ "$3" != base-apt ]\n');helper.chmod(0o755)
reg=registration.replace('/target',str(d/'target')).replace('/usr/lib/mi-founder-sources-enabled',str(mark)).replace('/usr/lib/mi-founder-sources',str(helper))
stub='set -e\nWAYPOINTS=\nNUM_STEPS=0\nPB_POSITION=0\ndb_progress () { :; }\n'
for name in ['check_target','get_mirror_info','install_live_system','pre_install_hooks','configure_apt_preferences','configure_apt','apt_update','post_install_hooks','install_extra','final_apt_preferences','cleanup']:
    stub+=name+' () { echo '+name+' >> "'+str(d/'trace')+'"; }\n'
q=d/'runner.sh';q.write_text(stub+runner+reg);r=subprocess.run(['sh',str(q)],text=True,capture_output=True)
trace=(d/'trace').read_text();record('exact-base-verifier-stops-before-APT',r.returncode,[1],trace,r.stderr,'exact runner/registration; explicit stubs')
assert 'verify:base-apt' in trace and 'apt_update' not in trace

d=fixture('all-actual-key-aliases')
for x in json.loads((P/'bundle-actual-iso-verification.json').read_text())['direct_actual_iso_small_file_reads']:
    if x['symlink_material_dereferenced_in_review_bundle']:
        alias(d,x['policy_path'],Path(x['actual_iso_path']).name)
r=invoke(d);record('all-actual-recorded-key-aliases',r.returncode,[0],r.stdout,r.stderr)
# Stock dispatcher silently skips non-executable proposal guards (reported original mode0644).
d=fixture('original-nonexecutable-guards');hooks=d/'hooks';hooks.mkdir()
for name in ['05mi-founder-sources','94zz-mi-founder-sources']:
    q=hooks/name;q.write_text('#!/bin/sh\nexit 10\n');q.chmod(0o644)
q=hooks/'95sentinel';q.write_text('#!/bin/sh\ntouch "'+str(d/'UNMOUNT')+'"\n');q.chmod(0o755)
stubbin=d/'bin';stubbin.mkdir();stub=stubbin/'log-output';stub.write_text('#!/bin/sh\nshift 2\n"$@"\n');stub.chmod(0o755)
boundary='PATH="'+str(stubbin)+':$PATH"; export PATH; db_progress () { :; }; db_subst () { :; }; logger () { :; };\n'
q=d/'dispatch.sh';q.write_text(finish.replace('. /usr/share/debconf/confmodule',boundary).replace('/usr/lib/finish-install.d',str(hooks)))
r=subprocess.run(['sh',str(q)],text=True,capture_output=True)
record('ORIGINAL-0644-guards-skipped-unmount-proceeds',r.returncode,[0],r.stdout,r.stderr,'exact finish dispatcher; nonexecutable failing fixture guards')
assert (d/'UNMOUNT').exists()

print(json.dumps({'cases':len(RESULTS),'passed':sum(x['passed'] for x in RESULTS)},indent=2))
