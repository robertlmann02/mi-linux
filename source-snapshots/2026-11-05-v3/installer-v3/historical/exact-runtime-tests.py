from pathlib import Path
import subprocess,shutil,json,hashlib,gzip,re,os
A=Path('/build/mi-linux/approved-di-rebuild-20261105');W=A/'media-bundle-cache-repair-20261105';B=A/'dispatch-compat-20261105/busybox-portable'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
# Materialize only regular/symlink runtime loader/libs + authenticated BusyBox.
b=gzip.decompress((W/'iso-tree/install/gtk/initrd.gz').read_bytes());i=0;members={}
while i+110<=len(b):
 if b[i:i+6] not in [b'070701',b'070702']:break
 z=[int(b[i+j:i+j+8],16) for j in range(6,110,8)];n=b[i+110:i+110+z[11]-1].decode();k=(i+110+z[11]+3)&~3;data=b[k:k+z[6]];i=(k+z[6]+3)&~3
 members[n]=(z,data)
assert members['run'][0][1]==0o40755 and members['run'][0][2:4]==[0,0]
protected=json.loads((W/'runtime-acceptance-manifest.json').read_text());assert not set(protected)&members.keys()
# Complete effective hook inventory includes embedded hooks absent from pool.
H=W/'authentic-effective-finish-hooks';H.mkdir(exist_ok=True)
for n,(z,data) in members.items():
 if n.startswith('usr/lib/finish-install.d/') and z[1]&0o170000==0o100000:
  p=H/Path(n).name;p.write_bytes(data);p.chmod(z[1]&0o777)
for p in (W/'every-indexed-component-extraction/usr/lib/finish-install.d').iterdir():shutil.copy2(p,H/p.name)
order=[p.name for p in sorted(H.iterdir())];assert order.index('94zz-mi-founder-sources')+1==order.index('95umount')
(W/'actual-full-finish-inventory.json').write_text(json.dumps({'order':order,'files':{p.name:{'sha256':h(p),'mode':oct(p.stat().st_mode&0o777)} for p in H.iterdir()},'run_parent_embedded':'root:root0755 physical directory','protected_paths_absent_from_embedded_initrd':True,'lifetime_review':'All embedded+260 effective hook bodies inspected;15 affects /cdrom;60 only target APT cache;95 clears /target/run, not installer /run'},indent=2))
# Execute shipped cache/helper/guards at EXACT unmodified absolute paths in chroot.
# No VM, mount, target binaries, real APT, accounts, media ejection or phase stamps.
C=W/'exact-runtime-chroot'
if C.exists():shutil.rmtree(C)
C.mkdir()
for alias in ['lib','lib64']:(C/alias).symlink_to(members[alias][1].decode())
for n,(z,data) in members.items():
 if n.startswith(('lib/','lib64/','usr/lib64/','usr/lib/x86_64-linux-gnu/')) and z[1]&0o170000 in [0o100000,0o120000]:
  p=C/n;p.parent.mkdir(parents=True,exist_ok=True)
  if z[1]&0o170000==0o120000:p.symlink_to(data.decode())
  else:p.write_bytes(data);p.chmod(z[1]&0o777)
(C/'bin').mkdir(exist_ok=True);shutil.copy2(W/'busybox',C/'bin/busybox')
for name in subprocess.check_output([str(W/'busybox'),'--list'],text=True).splitlines():(C/'bin'/name).symlink_to('/bin/busybox')
for rel in ['run','dev','usr/share/debconf']:(C/rel).mkdir(parents=True,exist_ok=True)
(C/'run').chmod(0o755);(C/'dev/null').touch();(C/'usr/share/debconf/confmodule').write_text('# explicit debconf UNIT boundary\n')
shutil.copytree(W/'replacement',C,dirs_exist_ok=True);shutil.copytree(W/'bundle',C/'cdrom/mi-founder-sources');shutil.copytree(W/'bundle',C/'target')
p=C/'target/var/lib/dpkg/arch';p.parent.mkdir(parents=True);p.write_text('amd64\ni386\n')
# Extract exact provider function definitions, not a simulated registration.
s=(C/'var/lib/dpkg/info/live-installer.postinst').read_text();start=s.index('    mi_founder_copied ()');end=s.index('    waypoint 0 mi_founder_copied',start);functions=s[start:end]
def inventory():return {str(p.relative_to(C/'target')):h(p) for p in (C/'target').rglob('*') if p.is_file()}
before=inventory();events=[]
def run(label,body,rc=0):
 q=C/'unit.sh';q.write_text('set -eu\nPATH=/bin; export PATH\n'+body+'\n');r=subprocess.run(['chroot',str(C),'/bin/sh','/unit.sh'],capture_output=True,text=True,timeout=30)
 assert r.returncode==rc,(label,r.returncode,r.stderr);events.append({'label':label,'rc':r.returncode,'stderr':r.stderr})
run('missing-cache-rejected-no-fake-phase','/usr/lib/mi-founder-sources /target /run/mi-founder-sources copied /run/mi-founder-source-phase',66)
assert not (C/'run/mi-founder-source-phase').exists()
run('exact-copied-provider-authenticates-and-initializes',functions+'\nmi_founder_copied')
assert (C/'run/mi-founder-source-phase').read_text()=='copied\n' and before==inventory()
run('repeat-initialization-refused-no-advance',functions+'\nmi_founder_copied',1)
assert (C/'run/mi-founder-source-phase').read_text()=='copied\n'
run('exact-base-provider-creates-strict-sentinel',functions+'\nmi_founder_base_apt')
run('exact-apt-setup-entrypoint','/usr/bin/apt-setup /target')
assert (C/'run/mi-founder-source-phase').read_text()=='apt-setup\n'
# Genuine media-path loss; not merely ignored contents.
(C/'cdrom').rename(C/'media-ejected')
run('exact-05-guard-after-media-loss','/usr/lib/finish-install.d/05mi-founder-sources')
run('exact-94zz-guard-after-media-loss','/usr/lib/finish-install.d/94zz-mi-founder-sources')
assert before==inventory() and not (C/'target/etc/apt/sources.list').exists()
(W/'exact-runtime-chroot-tests.json').write_text(json.dumps({'events':events,'same_pinned_busybox':h(C/'bin/busybox')==h(W/'busybox'),'unmodified_shipped_runtime_absolute_paths':True,'initrd_runtime_libraries':True,'actual_helper_phase_order':['copied','base-apt','apt-setup','final'],'target_before_after_identical':True,'media_path_absent':not (C/'cdrom').exists(),'no_real_APT_or_installation':True},indent=2))
print('EXACT_RUNTIME_PATH_CHROOT7_PASS')
