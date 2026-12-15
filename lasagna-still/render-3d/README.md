# 9:16 lasagna still (3D render)

```bash
npm install
python3 -m http.server 8765 &
node shot.js sharp.png 1 "" 1
node shot.js mask.png 1 "mode=mask" 1
python3 compose.py sharp.png mask.png ../cheesy-lasagna-9x16.jpg
```

`compose.py` adds the depth of field (sharp plate and slice, background blurred more toward the top) and a soft vignette.
