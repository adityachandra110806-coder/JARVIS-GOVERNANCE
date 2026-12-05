# RUNBOOK STAGE 0 check + STAGE 1 (HARDWARE_RUNBOOK.md:50, :56-60), run under nohup on the VM
export DEBIAN_FRONTEND=noninteractive
echo "== STAGE 0 =="; lsb_release -a 2>/dev/null; python3 --version
echo "== STAGE 1 =="
sudo -E apt-get update && sudo -E apt-get -o Dpkg::Options::=--force-confold -o Acquire::Retries=5 upgrade -y
sudo -E apt-get -o Acquire::Retries=5 install -y python3 python3-venv python3-pip git sqlite3 ufw curl jq
python3 --version    # expect 3.12.x
sudo dpkg --audit && echo "DPKG-AUDIT-CLEAN"
[ -f /var/run/reboot-required ] && echo REBOOT-REQUIRED || echo NO-REBOOT-NEEDED
echo "STAGE1-DONE"
