# OPERATOR STEP (not checklist text): add the read-only mountinfo diagnostic (captured outside session.log) to the evidence dir
install -o root -g root -m 0600 /home/jarvisadmin/diag-mountinfo-after-5.1.txt /root/b6m/diag-mountinfo-after-5.1.txt
sha256sum /root/b6m/diag-mountinfo-after-5.1.txt
