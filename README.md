# medicinal-plant-drying-biblio

Analysis code accompanying the F1000Research manuscript:

> **Medicinal Plant Drying and Bioactive Compound Retention: Bibliometric and Full-Text Synthesis**  
> F1000Research Manuscript ID: `197027`  
> Underlying and extended data: [https://doi.org/10.5281/zenodo.25175187](https://doi.org/10.5281/zenodo.25175187)

## Overview

This repository contains the Python and R scripts used for bibliographic corpus assembly, reference-key normalization, co-citation/bibliographic-coupling network construction (Leiden clustering, null-model comparison, main path analysis), dual-embedding topic modeling, inter-rater agreement, and summary figure generation.

## Repository Structure

- `scripts/` — Analysis pipeline scripts (33 files)
- `requirements.txt` — Python package dependencies
- `CITATION.cff` — Machine-readable citation metadata
- `LICENSE` — MIT License

### Scripts Included

- `scripts/a1_openalex.py`
- `scripts/a2_kunci_rujukan.py`
- `scripts/a3_skrining.py`
- `scripts/b1_suplemen_hhbk.py`
- `scripts/b2_suplemen_gabung.py`
- `scripts/b3_abstrak_indeks.py`
- `scripts/b3b_cek_scopus_idx.py`
- `scripts/b3c_cek_scopus_oa_saja.py`
- `scripts/b4_skrining_suplemen.py`
- `scripts/b5_gabung_label.py`
- `scripts/oa_client.py`
- `scripts/b10_penghubung.py`
- `scripts/b11_kanonis.py`
- `scripts/b12_teknologi.py`
- `scripts/b13_jangkar.py`
- `scripts/b14_rujukan_openalex.py`
- `scripts/b1_jaringan.py`
- `scripts/b2_model_nol.py`
- `scripts/b3_kekokohan.py`
- `scripts/b4_mainpath.py`
- `scripts/b5_embedding.py`
- `scripts/b6_kinerja.py`
- `scripts/b7_bertopic.py`
- `scripts/b8_uji_spesies.py`
- `scripts/b9_lembar_tema.py`
- `scripts/inti.py`
- `scripts/spesies.py`
- `scripts/buat_lembar_pengodean.py`
- `scripts/cek_akses.py`
- `scripts/cek_teks_hhbk.py`
- `scripts/kesepakatan_rq3.py`
- `scripts/lengkapi_bukti.py`
- `scripts/pilih_studi_inti.py`

## Reproducibility

1. Download the underlying dataset from Zenodo ([https://doi.org/10.5281/zenodo.25175187](https://doi.org/10.5281/zenodo.25175187)) and place the data tables in the project working directory.
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the scripts in `scripts/` in numbered/alphanumeric sequence. Scripts querying OpenAlex or Crossref respect `OPENALEX_API_KEY` if set in the environment.

## License

This software is distributed under the terms of the [MIT License](LICENSE).
