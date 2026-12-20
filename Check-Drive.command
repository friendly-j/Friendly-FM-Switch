#!/bin/zsh
# Read-only preflight for a mounted Mac volume. No sudo or raw disk access.
setopt null_glob
cd "${0:A:h}" || exit 1
tmp=$(mktemp -d) || exit 1
trap 'rm -f "$tmp/check"; rmdir "$tmp"' EXIT
cc -std=c11 -Os library.c check.c -o "$tmp/check" || exit 1
found=0
for vol in /Volumes/*(/N); do
  f="$vol/MBOOT/PROBE.BIN"
  [[ -f "$f" ]] || continue
  found=1
  print -r -- "Volume: $vol"
  if ! /usr/bin/cmp -s "${0:A:h}/drive/MBOOT/PROBE.BIN" "$f"; then
    print 'FAIL — test file differs or cannot be read.'
    continue
  fi
  print 'PASS — the Mac read all 32 KiB correctly.'
  for model in FM1 SMK37; do
    pkg="$vol/MBOOT/$model/CHECK.FWS"
    if [[ -f "$pkg" ]]; then
      "$tmp/check" "$model" "$pkg" || print "Package check failed for $model."
    else
      print "No optional package in $model."
    fi
  done
  info=$(/usr/sbin/diskutil info "$vol") || continue
  print -r -- "$info" | /usr/bin/grep -E 'File System Personality|Device Block Size|Protocol|Volume Read-Only|Disk Size'
  print 'Look for FAT32 and a 512-byte device block size. This does not test the FM-1 USB connection.'
done
if (( ! found )); then
  print 'No mounted test drive found. Copy drive/MBOOT to the top level of a spare FAT32 thumb drive first.'
fi
