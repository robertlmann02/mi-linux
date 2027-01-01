#!/bin/bash
set -eu
n=mi-alpha-tools-$(date +%s)
sudo -n docker run --name "$n" --cpus 1 --memory 1g --pids-limit 200 debian@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979 sh -ec 'export DEBIAN_FRONTEND=noninteractive; apt-get -o APT::Update::Error-Mode=any update; apt-get -y --no-install-recommends install qemu-system-x86 ovmf seabios grub-pc-bin grub-efi-amd64-bin grub-common mtools xorriso dosfstools squashfs-tools; apt-get clean'
sudo -n docker commit "$n" mi-alpha-tools:t1
