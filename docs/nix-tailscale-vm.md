# Nix + Tailscale VM Setup Notes

## What was set up
A Nix package manager environment plus a Tailscale node (`muse-vm`) on this
virtual machine, following a prepared guide step by step.

## Key facts
- Nix 2.35.2 installed via the version-pinned installer.
- Tailscale 1.104.7, node IP 100.102.140.35, tag `tag:muse` (receive-only ACL).
- The doctor script (`doctor.sh`) must exit 0 for the setup to count as done.

## Two problems and their fixes
1. Upstream Nix moved to 2.36.0 while the guide pinned 2.35.2. Fix: pin the
   installer URL to the 2.35.2 release.
2. Nix builds failed with mode-000 build directories on btrfs. Root cause:
   Nix chmods its temporary build dir to 0000 before cleanup, and the next
   build could not open the leftover directories. Fix: point Nix at a tmpfs
   build directory, `build-dir = /var/tmp/nix-builds` in `/etc/nix/nix.conf`.

## Open items
- Optional OpenAI-compatible API bridge (guide section 11) is still undecided.
- A boot hook (`nix-boot-trigger`) re-bootstraps Nix after each VM restart.
