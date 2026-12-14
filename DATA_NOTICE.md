# Data Notice

This notice explains the provenance of the data in this repository and separates the Emometria platform code from the third-party benchmark data it uses.

## Emometria platform code vs. benchmark data

- **Emometria platform code**: every Python module in this repository (`app.py`, `run_experiment.py`, the analysis and visualisation scripts, `config.py`, `__about__.py`, and so on) is original work by Rozi Qzamil, released under the MIT License (see [LICENSE](LICENSE)).
- **Benchmark data**: the emotion-classification items used by the experiment are derived from the **CuLEmo benchmark (Belay et al., 2025)**, a third-party resource. This data is **not** owned by Emometria and is **not** covered by the MIT License. It remains subject to its original terms.

The two are kept distinct on purpose. The MIT License covers the platform; the benchmark data carries its own terms. The platform is cited as software (`CITATION.cff`): Emometria 1.1.0, DOI [10.5281/zenodo.25173346](https://doi.org/10.5281/zenodo.25173346); all versions, DOI [10.5281/zenodo.25173345](https://doi.org/10.5281/zenodo.25173345).

## CuLEmo attribution

Emometria is built on the CuLEmo benchmark. The items in `data/` are derived from CuLEmo, and the country/condition framings used in the experiment follow the benchmark's design.

**CuLEmo must be cited separately** in any work that uses this repository. Emometria does not claim ownership of, or authorship over, the CuLEmo benchmark.

CuLEmo citation:

```
Tadesse Destaw Belay, Ahmed Haj Ahmed, Alvin Grissom II, Iqra Ameer,
Grigori Sidorov, Olga Kolesnikova, and Seid Muhie Yimam. 2025.
CULEMO: Cultural Lenses on Emotion - Benchmarking LLMs for Cross-Cultural
Emotion Understanding. In Proceedings of the 63rd Annual Meeting of the
Association for Computational Linguistics (Volume 1: Long Papers),
pages 18894-18909, Vienna, Austria. Association for Computational Linguistics.
DOI: 10.18653/v1/2025.acl-long.925.
```

### CuLEmo licence

The CuLEmo sources do not state one licence consistently: the Hugging Face dataset card states MIT, while the repository README describes CC BY 4.0 (research purposes only) and links to the CC BY-SA 4.0 licence text. Emometria does not resolve this discrepancy and does not choose among these licences on the authors' behalf. Users of Emometria should consult the original CuLEmo repository, dataset card and paper for the authoritative licence terms, attribution requirements and dataset usage conditions.

For clarity:

- The **Emometria platform code** is MIT licensed unless otherwise stated (see [LICENSE](LICENSE)).
- **CuLEmo and any benchmark-derived materials** (the items in `data/`, the gold labels in every result file, and the Study 2 records under `study2_runs/` and in the independent-check package) remain under their original authors' terms and attribution. They are **not** relicensed under the MIT License, and Emometria does not claim ownership of them.

## Use of the included data

- Any dataset-derived files included in this repository (under `data/`, and the gold labels embedded in the result files under `primary_run_data/` and `appendix_d_probe/`) are provided **only for research transparency and reproducibility**, so that readers of the dissertation can inspect what was classified and verify the reported analyses.
- Before reusing the benchmark data for any other purpose, consult the **original CuLEmo source** and comply with its licence and terms of use.
- If the CuLEmo terms and the MIT License appear to conflict for a given file, the CuLEmo terms govern that benchmark-derived data.

## Release assets that carry data (Emometria 1.1.0)

These files are published as assets of the GitHub Release, not added to git. Each contains CuLEmo-derived items and gold labels and goes out with this notice: the CuLEmo materials remain under their original authors' terms and attribution (Belay et al., 2025; see "CuLEmo licence" above, where the licence statements are reproduced as found) and are not relicensed under MIT.

- **`results.zip`**: the 72 Study 1 result files (three models, 24 files each) and nothing else, identity fixed by `study1_manifest.json`; 992,392 bytes, sha256 `cafe33a88c5d6c467c12985ee2419a720624926bef452e22b220e3e4ddea987f`, written deterministically by `tools/build_results_zip.py`. It lets anyone rebuild the Study 1 tables offline. The archive of 30 November 2026 (sha256 `9f59afffd7723206de5468323f0799dc9b8b49bd476c87a377f9d917eeb43355`) held the same 72 files and one macOS metadata file.
- **Study 2 record package, public copy** (`emometria_S2-2026_independent_check_public.zip`, sha256 `535b1b77297a0fc37c0a117087a727f1257b1caddb4004f77f61b13de53e3904`): the S2-2026 records and analysis. It is a copy of the private package in which the home-folder prefix of the machine that ran the study is written as `~` in `run_manifest.json` and `events.jsonl` only; every other file, every record file included, is copied byte for byte (`tools/build_public_package.py`). It carries both SHA256 lists: `SHA256SUMS.txt` of the public files and `SHA256SUMS_private.txt` of the private package, so that every record file can be matched to the private record of identity (`emometria_S2-2026_independent_check.zip`, sha256 `e9028b47f56109ad3176bf5dcbd8ebd12153613ba47bb5599131dec254338d8e`), which stays with the PI.
- **Study 2b record package** (`emometria_S2B-2026_independent_check.zip`, sha256 `a563fd9ef462c00942cfee22aa46f9cc109cec16d308678b7d34a1c2a6e34cc9`): the S2B-2026 records, run report, deviations and analysis, as built. In every text file of this package the home-folder path of the collecting machine is already written as `~` (its README says so; 12 run manifests and event logs differ from the raw files on the collecting machine in that path only).
- **Analysis tables** of both studies (`emometria_S2-2026_analysis_tables.zip`, `emometria_S2B-2026_analysis_tables.zip`) and the scripts and tables of the Study 2b independent check (`STUDY2B_independent_check_scripts.zip`).

Before publication every asset was scanned for the home-folder path, the user name of the collecting machine, key patterns and the exact key values used in the runs, with no hit.

## Model outputs

The per-item model predictions stored in `primary_run_data/` and `appendix_d_probe/` were generated by calling the respective model providers' APIs. They are included as research records. Provider terms of service apply to the use of those models; the stored outputs are reproduced here for transparency about what each model returned.

## Summary

| Component | Origin | Terms |
| --- | --- | --- |
| Platform code | Original (Rozi Qzamil) | MIT (see LICENSE) |
| Benchmark items (`data/`) | Derived from CuLEmo (Belay et al., 2025) | Original CuLEmo terms |
| Gold labels in result files | Derived from CuLEmo | Original CuLEmo terms |
| Model predictions | Provider APIs | Provider terms; reproduced for transparency |

If in doubt about reuse, start from the original CuLEmo publication and its licence.
