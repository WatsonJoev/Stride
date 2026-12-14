"""Build the PWA folder and data files from index.html. Run: python3 build.py"""
import json, pathlib, re
root = pathlib.Path(__file__).parent
s = (root/'index.html').read_text()
(root/'pwa/index.html').write_text(s.replace('<!--PWA-->','<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon.svg"><link rel="apple-touch-icon" href="icon-192.png"><meta name="apple-mobile-web-app-capable" content="yes">'))
print('pwa/index.html written')
