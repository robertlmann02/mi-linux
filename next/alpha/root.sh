#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
[[ -f /.dockerenv && -d /inputs && -d /output && $0 == /output/recipe ]] || exit 2
case ${1:-} in desktop|server) ;; *) exit 2;; esac
apt-get -o APT::Update::Error-Mode=any update
apt-get -y --no-remove --no-install-recommends dist-upgrade
p=(/inputs/mi-linux-core.deb systemd-timesyncd udev initramfs-tools live-boot live-boot-initramfs-tools busybox sudo locales grub-common grub-pc-bin grub-efi-amd64-bin iproute2 iputils-ping e2fsprogs cryptsetup-initramfs lvm2 rsync less nano kmod dbus procps logrotate pciutils usbutils systemd-resolved)
case $1 in
 server) p+=(/inputs/mi-linux-server.deb);;
 desktop) p+=(/inputs/mi-linux-{gnome,desktop}.deb live-config live-config-systemd user-setup calamares calamares-settings-debian cups simple-scan bluez network-manager-gnome gnome-system-monitor orca gnome-terminal gnome-software-plugin-flatpak fonts-dejavu-core mesa-utils libgl1-mesa-dri wireplumber plymouth);;
 *) exit 2;;esac
apt-get -y --no-remove --no-install-recommends install "${p[@]}"
apt-get check
dpkg --audit | tee /output/audit; test ! -s /output/audit
cp /usr/lib/mi-linux/release /etc/mi-release
printf 'PRETTY_NAME="MI Linux 2027.1 Alpha 1 %s"\nVERSION_CODENAME=trixie\n' "$1" >>/etc/mi-release
ln -sfn mi-release /etc/os-release
printf 'mi-linux\n' >/etc/hostname
printf '127.0.0.1 localhost\n127.0.1.1 mi-linux\n::1 localhost ip6-localhost\n' >/etc/hosts
rm -f /usr/sbin/policy-rc.d /etc/apt/apt.conf.d/docker* /etc/dpkg/dpkg.cfg.d/docker* /var/lib/systemd/random-seed /var/lib/dbus/machine-id /etc/ssh/ssh_host_* /var/lib/systemd/credential.secret
: >/etc/machine-id
ln -s /etc/machine-id /var/lib/dbus/machine-id
sed -i 's|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list.d/debian.sources
cat >/etc/apt/apt.conf.d/99mi-security <<'EOF'
#clear Unattended-Upgrade::Origins-Pattern;
#clear Unattended-Upgrade::Allowed-Origins;
Unattended-Upgrade::Origins-Pattern { "origin=Debian,codename=trixie-security,label=Debian-Security"; };
Unattended-Upgrade::Automatic-Reboot "false";
APT::Periodic::Enable "1";
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
APT::Update::Error-Mode "any";
Acquire::Check-Valid-Until "true";
EOF
cat >/etc/nftables.conf <<'EOF'
flush ruleset
table inet mi {
 chain input { type filter hook input priority 0; policy drop;
 iifname lo accept
 ct state established,related accept
 meta l4proto { icmp, ipv6-icmp } accept
 udp sport 67 udp dport 68 accept
 udp sport 547 udp dport 546 accept
 }
 chain forward { type filter hook forward priority 0; policy drop; }
}
EOF
systemctl enable apt-daily.timer apt-daily-upgrade.timer nftables systemd-timesyncd systemd-resolved apparmor
if [[ $1 == server ]];then
 printf '[Match]\nName=en* eth*\n[Network]\nDHCP=yes\n' >/etc/systemd/network/20-mi.network
 systemctl enable systemd-networkd
 systemctl set-default multi-user.target
else systemctl set-default graphical.target; fi
update-initramfs -u -k all
cp /boot/vmlinuz-* /output/vmlinuz; cp /boot/initrd.img-* /output/initrd.img
dpkg-query -W -f='${db:Status-Abbrev}\t${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n' >/output/inventory.tsv
apt-config dump >/output/apt-config.txt
cp /var/lib/apt/lists/*InRelease /output/
apt-get clean
rm -rf /var/lib/apt/lists/* /var/log/apt/* /var/log/dpkg.log
