#!/bin/bash
# Guest-level firewall: Runs inside the Alpine VM

set -e
nft flush ruleset
nft add table inet filter

nft add chain inet filter input { type filter hook input priority 0 \; policy drop \; }
nft add chain inet filter output { type filter hook output priority 0 \; policy drop \; }
nft add rule inet filter input tcp dport 2222 accept
nft add rule inet filter input udp dport 2222 accept
# Allow local traffic
nft add rule inet filter input iif lo accept
nft add rule inet filter output oif lo accept

# Allow specific outbound traffic[cite: 4]
nft add rule inet filter output ip daddr 104.16.0.0/12 tcp dport { 80, 443 } ct state new,established accept
nft add rule inet filter output ip daddr 104.16.0.0/12 udp dport 53 ct state new,established accept

echo "✅ Guest Firewall Active: VM process traffic strictly filtered."
