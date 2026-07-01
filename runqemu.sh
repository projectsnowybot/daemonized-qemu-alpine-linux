sudo qemu-system-x86_64 \
  -enable-kvm \
  -m 1024 \
  -smp 2 \
  -drive file=alpine-guest.qcow2,if=virtio \
  -net nic,model=virtio \
  -net user,hostfwd=tcp::2222-:22 \
  -display none \
  -daemonize