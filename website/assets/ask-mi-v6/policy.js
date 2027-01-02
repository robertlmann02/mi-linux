// Only persist enumerated setup choices, never paths, user text or supplied hashes.
const images = {
  Desktop: 'mi-linux-desktop-2027.1-alpha1-amd64.iso',
  Server: 'mi-linux-server-2027.1-alpha1-amd64.iso',
  Founder: 'mi-linux-forky-founder-amd64.iso',
};
const choices = ['Desktop', 'Server'];
const systems = ['Windows', 'macOS', 'Linux'];
const support = 'MI Linux 2027.1 Alpha 1 supports compatible physical computers and virtual machines.';
const needs = 'You’ll need a compatible 64-bit Intel or AMD system with UEFI.';
const server = 'The documented minimal installation uses a serial console at 115200 baud. Keep services isolated, install security updates including the kernel and sudo, and restart before allowing incoming connections.';
const safety = 'Writing a USB erases the selected drive. Back up first. Check the model and capacity and stop if you’re unsure which drive is selected.';
const check = 'Use only your edition’s files. Confirm the signing key fingerprint independently with Mann Industries. Verify the signature on the signed checksum list, then check the exact ISO filename and checksum against that list. Stop if any check fails.';
const founder = 'Founder Preview is the December 12, 2026 desktop based on Debian Testing (Forky). Ongoing security fixes aren’t assured.';
const projects = /nextcloud|talk bridge|hermes|mann memory|waydroid|fedora|other projects|all github projects|build a pc|install a project|linux and pcs/;

export function diskRisk(q) {
  return /\b(?:eras(?:e[sd]?|ing)|wip(?:e[sd]?|ing)|delet(?:e[sd]?|ing)|overwrite|destroy|lose (?:my|the)|which (?:drive|disk))\b|\/dev\//i.test(q) ||
    /\b(?:re)?format(?:s|ted|ting)?\s+(?:(?:the|a|my|this|that|your|selected|hard|entire|external|target)\s+)*(?:usb|drives?|disks?|ssd|hdd|partitions?|volumes?|it|everything|windows)\b/i.test(q) ||
    /\b(?:disk|drive|usb|partition|volume|ssd|hdd)\b.*\b(?:re)?format(?:ted|ting)\b/i.test(q) || /^(?:re)?format$/.test(q);
}

// Only canonical labels may enter session storage.
const services = ['Nginx', 'PostgreSQL', 'Nextcloud', 'Apache', 'MariaDB', 'MySQL', 'Redis', 'Docker', 'Podman', 'Kubernetes', 'Samba', 'Plex', 'Jellyfin', 'VPN', 'WireGuard', 'SSH', 'DNS', 'PHP', 'web server', 'file server', 'mail server', 'database', 'hosting'];
export function editionGuide(q, state) {
  const has = re => re.test(q);
  const c = state.setup ||= {};
  const image = Object.keys(images).find(k => q.split(/[\s"'()\/\\]+/).includes(images[k]));
  const old = has(/founder|forky|2026-12-12/);
  const alpha = has(/2027|alpha|trixie/);
  const headless = /\bserver\b|headless|serial console|115200|home ?lab|without (?:a )?(?:screen|monitor|display|desktop)/.test(q.replace(/\b(?:web|file|mail|database|media|game|print|dns|vpn) server\b/g, ''));
  const graphical = has(/\bdesktop\b|gnome|graphical|calamares|everyday use|web browsing/) && !has(/without (?:a )?desktop/);
  const physical = has(/physical|bare[ -]?metal|real (hardware|computer)|\b(?:pc|laptop|computer|notebook)\b/);
  const vm = has(/\bvms?\b|virtual machines?|virtualbox|vmware|qemu|hyper-v/);
  const usb = has(/usb|flash drive|thumb drive|bootable (media|stick)|rufus|etcher|ventoy/);
  const verify = has(/sha.?256|sha.?512|checks?um|verif|hash|signature|signing key|fingerprint|\.iso\b/);
  const active = c.active && !state.paused;
  const serviceText = q.replace(/\bpostgres\b/g, 'postgresql');
  const workload = services.filter(name => new RegExp(`\\b${name}s?\\b`, 'i').test(serviceText));
  const changing = usb || verify || (!workload.length && has(/\binstall(?:ing|ation)?\b/)) || has(/\b(?:downloads?|updates?|upgrades?|requirements?|secure boot|known issues|roadmap|firmware|uefi|checklist|compare|which edition|projects?|bridge|hermes|talk|mann memory)\b/);
  const production = has(/\b(?:production|prod|live workload|live deployment|go live)\b/) ||
    active && !changing && (c.intent === 'production' || workload.length > 0);
  const explicit = old || alpha || image || has(/mi[ -]?linux|\bisos?\b/);
  if (!explicit && !usb && !verify && !(production && workload.length) && (has(projects) || (state.product !== 'MI Linux' && !production && !headless && !graphical))) {
    c.active = false;
    return;
  }
  if (has(/^(pause|change topic|share|skip)$/)) return;
  const risky = diskRisk(q);
  if (!explicit && !headless && !graphical && !vm && !usb && !verify && !production && !risky &&
      !has(/\binstall(?:ing|ation)?\b|\bdownloads?\b|try (it|this)|live trial|live session|without installing|secure boot|firmware|uefi|bare[ -]?metal|physical (system|machine|hardware|computer)|known issues|which (one|version|edition)|\beditions\b|\bdebian\b|roadmap|latest release|what can i (get|try)|available (now|today)|where .*get it|daily driver|disk encryption|security updates|\bapt\b|\bupdates?\b|\bupgrad/)
      && !(physical && has(/put|run|use|work|support|compatible|boot/)) && !(active && !has(/projects|github|assistant|pc build|what did i|repeat my/)) && !(q === 'resume' && c.active)) return;

  state.paused = false;
  c.active = true;
  if (physical !== vm) c.where = vm ? 'VM' : 'physical computer';
  if (has(/windows|powershell/)) c.os = 'Windows';
  else if (has(/mac ?os|\bmac\b/)) c.os = 'macOS';
  else if (/\blinux\b|sha256sum/.test(q.replace(/mi[ -]?linux/g,''))) c.os = 'Linux';
  const selected = image || (old && !alpha ? 'Founder' : headless !== graphical ? (headless ? 'Server' : 'Desktop') : '');
  if (selected && c.edition !== selected || alpha && c.edition === 'Founder') {
    c.edition = selected;
    c.file = false;
  }
  if (image) c.file = true;
  const ed = c.edition;
  const isOld = ed === 'Founder';
  const isServer = ed === 'Server';
  const install = isOld ? 'founderUSB' : ed ? ed+'Install' : 'alphaInstall';
  const download = isOld ? 'founderISO' : ed ? ed+'ISO' : 'alpha';
  const validation = isOld ? 'verify' : 'alphaVerify';
  const links = [install, download, validation];
  const reply = (answer, links, buttons = [], intent = '') => {
    c.intent = intent;
    const targets = [...new Set(links.map(key => key === 'help' ? install : key))];
    return {answer, links: targets, buttons, topic:'linux-'+download, mode:'guide'};
  };
  const setup = ed || c.where ? `${isOld ? 'Founder Preview' : ed || 'MI Linux'}${c.where ? ' on a '+c.where : ''}: ` : '';
  const pending = c.intent;
  const more = active && has(/^(?:(?:please |can you |could you )*(?:give me |show me |tell me )?(?:more(?: info(?:rmation)?| details)?|simpler|plain english|explain (?:that|it)|walk me through it|(?:show )?technical details|advanced(?: mode)?)(?: please)?)$/);
  const technical = state.style === 'technical';
  const styleButton = technical ? 'Walk me through it' : 'Show technical details';
  const clarify = selected || alpha || physical || vm || more || has(/^(yes|no|resume)$/);
  if (has(/no serial|without (?:a )?serial|(?:dont have|do not have|lack).*serial/) || pending === 'console' && q === 'no') c.console = 'no';
  else if (has(/(?:have|access to|using) (?:a )?serial/) || pending === 'console' && q === 'yes') c.console = 'yes';
  if (has(/\.iso\b/) && !image) {
    c.file = false;
    return reply('I can’t match that filename to a published ISO. Stop and check the original name on the download page. Share only the ISO filename, not its folder.', [ed ? download : 'download','help'], [], 'verify');
  }
  if (risky)
    return reply(setup+safety+' Installation can erase personal files and other operating systems. I can’t choose a drive for you.', [install]);
  if (production) {
    if (isOld) return reply(setup+founder+' Founder Preview is not intended for production.', ['founderRelease','security'], [], 'production');
    if (workload.length) c.workload = workload;
    else if (pending !== 'production') delete c.workload;
    const apps = c.workload?.join(', ');
    const advice = apps ? `I can’t confirm production compatibility for ${apps}. Check the required versions and dependencies. ` : '';
    return reply(setup+advice+'Alpha 1 is still being tested. Before moving a live workload, check your applications, security updates, backups and recovery process on a separate system. Keep a verified backup and a plan to restore your previous setup. '+(isServer ? server+' ' : '')+(apps || pending === 'production' ? '' : 'Which services do you plan to run?'), [install,'updates','security'], [], 'production');
  }
  if (old && alpha && verify) return reply('No. Do not use Founder checksums for Alpha. '+check, ['alphaVerify',download]);
  const nextTask = has(/install|require|secure boot|compatib|issue|update|download|production|which one/);
  if (verify || !usb && !nextTask && pending === 'verify' && (clarify || has(/windows|mac|linux|powershell|file|match/))) {
    const sources = ed ? [validation,download] : ['download'];
    const intro = isOld ? 'Founder uses its own SHA256 and file size. ' : '';
    if (!c.os) return reply(setup+intro+(!c.file ? 'Keep the ISO filename handy. ' : '')+'Are you checking the download on Windows, macOS or Linux?', sources, systems, 'verify');
    if (!c.file || !ed) return reply(setup+intro+'What’s the ISO filename? Share just the name ending in .iso, not the folder.', sources, [], 'verify');
    const gap = !isOld && c.os && c.os !== 'Linux';
    const info = isOld ? 'Compare the full SHA256 and exact byte count with Founder Preview only. Stop if either differs.' : gap ? `Confirm the key fingerprint independently and verify the signed list first. On ${c.os}, use ${c.os === "Windows" ? "Get-FileHash in PowerShell" : "shasum -a 256 in Terminal"} to compare the full SHA256 with your edition’s list. Commands were checked on Linux, not natively on ${c.os}. Stop and get help if any check fails.` : check;
    return reply(setup+info, gap ? [...sources,'help'] : sources, [], 'verify');
  }
  if (usb || pending === 'usb' && clarify && !nextTask) {
    if (!ed) return reply('Which download do you have — Desktop 2027.1, Server 2027.1 or Founder Preview? The steps depend on the image. Writing a USB erases the selected drive.', ['download'], [...choices,'Founder Preview'], 'usb');
    return reply(setup+(isOld ? 'Verify the Founder SHA256 and file size first, then follow the Founder Preview USB guide. ' : 'Verify the signed checksum list and ISO before writing the whole image to a spare USB. Follow the installation guide, checking the drive model and capacity before confirming. ')+safety, [install,validation,'help'], [], 'usb');
  }
  if (isOld) return reply(founder+' Use its own verification files and USB guide. A direct upgrade to 2027.1 hasn’t been verified.', has(/issues|notes|retest/) ? ['founderIssues','founderRelease'] : links, ['How do I verify this ISO?', 'Founder USB', 'Founder checklist']);
  if (has(/secure boot/) || more && pending === 'boot') return reply(setup+'Our VM tests used Secure Boot turned off inside the virtual machine. Leave your computer’s firmware settings unchanged.', [install,'alphaIssues'], [], 'boot');
  if (has(/security|updates?|upgrad|channel|\bapt\b/) || more && pending === 'updates') {
    const commands = technical || has(/\bapt\b|commands?|^more/);
    const steps = commands ? 'Run sudo apt update. Stop on errors, including signature warnings. Otherwise run sudo apt upgrade, review changes before confirming and restart before accepting incoming connections.'
      : 'Follow the update guide. Stop on errors or signature warnings. Review changes before confirming and restart before allowing incoming connections.';
    const note = isServer ? ' Include security fixes for the kernel and sudo.' : ' Public enrollment in the signed update channel hasn’t opened.';
    return reply(setup+'Alpha 1 updates are manual. Use an isolated network for outbound updates. '+steps+note, ['updates','security',install], [commands ? 'Walk me through it' : 'Show technical details'], 'updates');
  }
  if (has(/issues|compatib|hardware test|tested|firmware|encrypt|wont boot|problems|minimum|\bram\b/) || more && pending === 'issues') return reply(setup+support+' Published installation tests cover VMs. Neither image includes non-free firmware. Check your devices first. Hardware, encryption and minimum memory and storage requirements are still being tested. '+(isServer ? server : needs), ['alphaIssues',install], [], 'issues');
  if (has(/roadmap|next release|release date/)) return reply('Alpha 1 is available now. Desktop and Server advance separately based on testing. Quarterly reviews don’t guarantee new releases.', ['roadmap',download]);
  if (has(/which (one|version|edition)|compare|difference/) || headless && graphical || more && pending === 'compare') return reply('Desktop gives you a graphical workspace with windows and menus. Server uses the command line. Which sounds right for you?', ['DesktopISO','ServerISO'], choices, 'compare');
  const trial = has(/try (?:it|this|mi linux|desktop)|live trial|live session|without installing/) || pending === 'trial' && clarify && !nextTask;
  if (trial && !isServer) {
    c.edition = 'Desktop';
    const where = c.where ? ` on a ${c.where}` : '';
    const first = c.where === 'VM' ? 'Use a new 64-bit UEFI VM with a blank virtual disk. Attach the verified ISO and choose the live session, not Install. Leave your computer’s firmware settings unchanged.'
      : c.where ? 'Verify the ISO first. Use a spare USB and choose the live session, not Install. '+safety
      : 'A virtual machine runs inside your current system. Which would you like to use: a physical computer or a virtual machine?';
    const buttons = c.where ? ['How do I verify this ISO?',styleButton] : ['Physical computer','Virtual machine'];
    return reply(`Try Desktop${where} without installing it. `+(technical ? 'The live session runs GNOME. Leave the Calamares installer closed. ' : '')+first, ['DesktopInstall','DesktopISO'], buttons, 'trial');
  }
  if (!ed) {
    const pc = physical || vm || has(/install|put it on/);
    return reply((pc ? 'Yes. ' : '')+support+' '+(pc ? '' : 'Both editions are available now on Debian 13 Stable. Desktop has a live GNOME workspace. Server uses the command line. ')+(has(/try|live session/) ? 'You can try Desktop before installing. ' : '')+'Are you setting up Desktop or Server?', pc ? [install,'alpha','alphaVerify'] : ['alpha',install,'alphaVerify'], choices, 'choose');
  }
  const consoleCheck = isServer && !c.console;
  const serverDetails = technical ? server : 'Setup uses a serial console (a text connection) at 115200 baud. Install security updates manually and restart before allowing incoming connections.';
  const details = isServer ? serverDetails : 'Try the live GNOME desktop without installing. Check your display, Wi-Fi and sound.'+(technical ? ' Calamares is the graphical installer. Leave it closed during the trial.' : '');
  if (isServer && c.console === 'no') return reply(setup+'The documented setup uses a serial console at 115200 baud. Without console access, stop and ask for help before starting.', [install,download], ['I have a serial console'], 'console');
  const environment = c.where === 'VM' ? ' Use a blank virtual disk. Attach the verified ISO, install offline, disconnect the ISO and restart. Leave your computer’s firmware settings unchanged.'+(isServer ? '' : ' Block incoming connections until updated.') : c.where ? ' Verify the ISO and back up first. Check storage and network detection. Identify the drive by model and capacity. Stop if unsure.' : '';
  const statement = has(/support|can i|can it/) ? support+' ' : '';
  const question = consoleCheck ? ' Do you have access to a serial console?' : !c.where ? ' Are you using a physical computer or a virtual machine?' : '';
  const buttons = consoleCheck ? ['Yes','No'] : c.where ? ['How do I verify this ISO?'] : ['Physical computer','Virtual machine'];
  return reply(statement+setup+needs+' '+details+environment+question, links, [...buttons,styleButton], consoleCheck ? 'console' : 'setup');
}
