install -d -o root -g root -m 0755 /usr/local/lib/b6manual
install -o root -g root -m 0644 /root/b6m/drv.py /usr/local/lib/b6manual/drv.py
sha256sum /usr/local/lib/b6manual/drv.py
python3 -I -c 'import ast,sys; ast.parse(open(sys.argv[1]).read()); print("parse ok")' /usr/local/lib/b6manual/drv.py
