# Zenodo version 2.1.0

In July 2026 the paper was deposited as five separate Zenodo records, one per file. Published DOIs cannot be merged. This version puts everything into the record that holds the paper, [21699161](https://zenodo.org/records/21699161). Its DOI for all versions, [10.5281/zenodo.21699160](https://doi.org/10.5281/zenodo.21699160), always opens the latest version and is the one to cite.

| File | Source |
| --- | --- |
| Paper | [paper/main.pdf](../../paper/main.pdf) |
| Copy with line numbers | [paper/review.pdf](../../paper/review.pdf) |
| LaTeX source | [arxiv_source.tar.gz](../arxiv_source.tar.gz) |
| Verification archive | Built by [build_archive.py](build_archive.py) from committed files, with [its own README](ARCHIVE_README.md) |

[zenodo-deposit.json](zenodo-deposit.json) holds the metadata and the file list. The archive is not committed, because it only repeats files of this repository.

## Publish

**Not yet.** The author first decides whether the examples with a fixed state and with three parties stay in the paper ([decision 3](../../../qubit_povm_pvm_pra_referee_20261228/REFEREE_REPORT.md#decisions-for-the-author)).

The archive is built only from committed files, and it names the commit. So prepare that commit first:

1. Set `publication_date` in the manifest to the current day. In 2027, also change the year in [CITATION.cff](../../CITATION.cff) and in the paper's [data citation](../../paper/references.bib), and rebuild the paper.
2. Refresh the checksum lists: `python3 qubit_povm_pvm_minimum_settings/version2_completion_20260921/refresh_repository_manifests.py`.
3. Commit and push.

If the proofs, certificates or checks differ from the commit that the paper cites, `build_archive.py` stops. In that case commit them, enter the new commit in [references.bib](../../paper/references.bib), [build_archive.py](build_archive.py) and [ARCHIVE_README.md](ARCHIVE_README.md), rebuild the paper with `bash paper/build.sh --submission` in the project folder, and repeat steps 2 and 3.

Then run these from the repository root on `main`, one at a time:

```sh
python3 qubit_povm_pvm_minimum_settings/submission/zenodo-v2.1.0/build_archive.py
python3 zenodo_deposit_tool/zenodo.py stage qubit_povm_pvm_minimum_settings/submission/zenodo-v2.1.0/zenodo-deposit.json --new-version-of 21699161
python3 zenodo_deposit_tool/zenodo.py inspect qubit_povm_pvm_minimum_settings/submission/zenodo-v2.1.0/zenodo-deposit.json
python3 zenodo_deposit_tool/zenodo.py publish qubit_povm_pvm_minimum_settings/submission/zenodo-v2.1.0/zenodo-deposit.json --confirm-id DRAFT_ID
```

`stage` prints the draft ID and changes nothing that is public. The tool remembers the draft for this checkout only, so run all steps in the same one. If the archive is built again after a new commit, delete the old copy from the draft on Zenodo before staging again.

Publication is permanent. Do not make a GitHub release for this version, because that would create another separate DOI. The API that the tool uses for deposits cannot store the author role “Researcher” that version 1.1.0 shows, so version 2.1.0 has none.

## Mark the other four records

After the new version is public, add the relation "is obsoleted by 10.5281/zenodo.21699160" to records 21699069, 21699181, 21699205 and 21699224. Their files, DOIs and other links stay as they are. The command below shows the change for one record. Repeat it with `--confirm-id` and the same record number to publish the change.

```sh
python3 zenodo_deposit_tool/zenodo.py add-link 21699205 --relation isObsoletedBy --doi 10.5281/zenodo.21699160 --resource-type publication-preprint
```
