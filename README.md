# ClipBox - Show last clipboard text for linux

## Build the program with pyinstaller

```
sudo apt install python3-venv python3-gi gir1.2-gtk-3.0 binutils

python3 -m venv --system-site-packages ~/clipbox-build
~/clipbox-build/bin/pip install pyinstaller

~/clipbox-build/bin/pyinstaller --onefile --name clipbox clipbox.py

```

> The binary will be ./dist/clipbox
