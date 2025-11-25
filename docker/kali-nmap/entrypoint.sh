#!/bin/bash
set -e

# Optionally override the kali user's password via env var
if [ -n "$KALI_PASSWORD" ]; then
  echo "kali:${KALI_PASSWORD}" | chpasswd
fi

# Start SSH daemon in the foreground
/usr/sbin/sshd -D -e
