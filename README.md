# esnaf-ordusu

Automation that turns a local-business JSON record (name, category, phone, address, opening hours) into a ready one-page demo website, and batch-builds demos from a CSV lead list. Real business data is not included in this repo.

## Run
    python3 build.py --test             # self-test
    python3 build.py isletmeler/*.json  # -> demos/<slug>/index.html
    python3 toplu.py                    # batch from hedefler.csv

hedefler.csv columns: ad,kat,puan,tel,mobil,adres,saat,maps,ilk30 (fake sample: cp hedefler.example.csv hedefler.csv)
Templates: sablon/ (tokens.css, base.css, style.css).
