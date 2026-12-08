scp -P 2222 <vm-user>@127.0.0.1:b6m-evidence.tar.gz .
sha256sum b6m-evidence.tar.gz          # must equal the value printed on the VM
tar -tzvf b6m-evidence.tar.gz | awk '{print $1, $6}' | grep -Ev '^[d-][rwx-]{9} b6m(/|$)' || echo "archive members OK"
