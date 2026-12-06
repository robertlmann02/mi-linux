from pathlib import Path
import json,subprocess,hashlib,shutil,re,tarfile,io,os
A=Path('/build/mi-linux/approved-di-rebuild-20261105');W=A/'media-bundle-cache-repair-20261105';R=W/'replacement';M=json.loads((W/'runtime-acceptance-manifest.json').read_text())
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(args,**kw):return subprocess.run(args,check=True,**kw)
vs={v['record']['Package']:v for v in json.loads((A/'current-media-verified.json').read_text())}
assign={'base-installer':['usr/lib/base-installer/library.sh','usr/lib/mi-founder-sources','usr/lib/mi-founder-source-cache','usr/lib/mi-founder-sources-enabled','usr/lib/finish-install.d/05mi-founder-sources','usr/lib/finish-install.d/94zz-mi-founder-sources'],'live-installer':['var/lib/dpkg/info/live-installer.postinst'],'apt-setup-udeb':['usr/bin/apt-setup']}
proof=[];(W/'derivatives').mkdir(exist_ok=True)
for pkg,rels in assign.items():
 v=vs[pkg];src=Path(v['path']);assert h(src)==v['record']['SHA256'] and src.stat().st_size==int(v['record']['Size'])
 d=W/'package-trees'/pkg;assert not d.exists();d.mkdir(parents=True)
 run(['dpkg-deb','-R',str(src),str(d)])
 before={str(p.relative_to(d)):(h(p),format(p.stat().st_mode&0o777,'04o')) for p in d.rglob('*') if p.is_file() and not p.is_symlink()}
 for rel in rels:
  target=d/'DEBIAN/postinst' if rel=='var/lib/dpkg/info/live-installer.postinst' else d/rel
  target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(R/rel,target);target.chmod(int(M[rel]['mode'],8));assert h(target)==M[rel]['sha256']
 c=d/'DEBIAN/control';text=c.read_text();old=re.search(r'^Version: (.+)$',text,re.M)[1];new=old+'+mi20261105.4';text=re.sub(r'^Version: .+$','Version: '+new,text,flags=re.M);c.write_text(text)
 after={str(p.relative_to(d)):(h(p),format(p.stat().st_mode&0o777,'04o')) for p in d.rglob('*') if p.is_file() and not p.is_symlink()}
 allowed={'DEBIAN/control'}|{('DEBIAN/postinst' if x=='var/lib/dpkg/info/live-installer.postinst' else x) for x in rels}
 changed={x for x in set(before)|set(after) if before.get(x)!=after.get(x)};assert changed<=allowed,(pkg,changed-allowed)
 dest=W/'derivatives'/f'{pkg}_{new.replace(":","%3a")}_{v["record"]["Architecture"]}.udeb'
 run(['dpkg-deb','--root-owner-group','-Zgzip','-b',str(d),str(dest)])
 for arg in ['--fsys-tarfile','--ctrl-tarfile']:
  data=subprocess.check_output(['dpkg-deb',arg,str(dest)])
  with tarfile.open(fileobj=io.BytesIO(data)) as tf:
   for t in tf:assert t.uid==0 and t.gid==0,(pkg,t.name,t.uid,t.gid)
 extract=W/'component-extraction'/pkg;extract.mkdir(parents=True);run(['dpkg-deb','-x',str(dest),str(extract)]);run(['dpkg-deb','-e',str(dest),str(extract/'DEBIAN')])
 for rel in rels:
  q=extract/'DEBIAN/postinst' if rel=='var/lib/dpkg/info/live-installer.postinst' else extract/rel
  assert h(q)==M[rel]['sha256'] and format(q.stat().st_mode&0o777,'04o')==M[rel]['mode']
 proof.append({'package':pkg,'stock':v,'derivative_path':str(dest),'derivative_version':new,'derivative_sha256':h(dest),'derivative_bytes':dest.stat().st_size,'changed_paths':sorted(changed),'all_other_regular_files_unchanged':True,'tar_ownership':'0:0','signature':'unsigned private derivative; NOT original Debian signed archive'})
(W/'derivative-provenance.json').write_text(json.dumps(proof,indent=2)+'\n')
# Compose the effective extraction including maintainer-script registration.
eff=W/'effective-components';eff.mkdir(); (eff/'usr/bin').mkdir(parents=True)
for v in proof:
 src=W/'component-extraction'/v['package']
 shutil.copytree(src,eff,dirs_exist_ok=True,ignore=shutil.ignore_patterns('DEBIAN'))
 info=eff/'var/lib/dpkg/info';info.mkdir(parents=True,exist_ok=True)
 for p in (src/'DEBIAN').iterdir():
  if p.name!='control':shutil.copy2(p,info/(v['package']+'.'+p.name))
run(['python3',str(W/'construction-acceptance.py'),str(eff),str(W/'bundle')],stdout=(W/'packaged-construction-acceptance.json').open('w'))
print(json.dumps(proof,indent=2))
