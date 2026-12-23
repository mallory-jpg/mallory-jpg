# build

Draws every picture in `../assets`. The README only points at those files.

```
pip install fonttools uharfbuzz
python3 build.py            # every picture
python3 build.py header     # one job
```

Jobs: `header` `typing` `buttons` `stats` `sections` `tile_hourwatch` `tile_economist` `tile_scaries` `tile_more` `stack` `footer`.

The words drawn into the pictures live in `CONTENT` at the top of `build.py`. The typefaces
(Bodoni Moda, Poiret One, Space Mono, Limelight, all OFL) download into `build/fonts` on the first run.
