# baboon-itrails

[iTRAILS](https://github.com/munch-group/itrails) on phased baboon genomes:
the speciation times, ancestral population sizes and gene-tree states along
the genome of four baboon species (hamadryas, papio, olive, with
cynocephalus as outgroup), from PGDP chromosome 20 called against Panu 3.0.

A gwf parent project: the analysis is the
[itrails module](https://github.com/munch-group/itrails), a git submodule in
`modules/itrails/`, configured by `analyses.yml`.

## Contents

| Path | What |
|:---|:---|
| `analyses.yml` | the analysis: VCF, reference, samples, iTRAILS config, window size |
| `config/baboons.yaml` | the iTRAILS optimization config (parameter ranges, species) |
| `modules/itrails/` | the itrails module, a git submodule |
| `workflow.py`, `_gwfmodule.py`, `.gwfconf.json` | the workflow's entry point and helpers, the itrails module's copies (from the munch-group-tool template) |
| `data/` | `papio_anubis_ancestor_20.fa` and its `.fai`: the reference (not in git) |
| `notebooks/` | `notebook.ipynb` (results: parameters, species tree, demography), `utils.py`, `trio_tree.py` |
| `test/test_project.py` | checks of the workflow definition (`pixi run test`) |
| `steps/` | workflow output (not in git) |

## Setting up

```bash
git clone --recurse-submodules https://github.com/munch-group/baboon-itrails.git
cd baboon-itrails
pixi install --frozen
pixi run install-envs      # the environments the jobs run in (the itrails module's)
```

`data/papio_anubis_ancestor_20.fa` is not in git (73 MB): copy it into
`data/` and index it (`pixi run samtools faidx data/papio_anubis_ancestor_20.fa`).
The workflow reads the windows from the index, so it must exist before the
workflow is defined.

## Running

```bash
pixi run gwf config set backend slurm   # once
pixi run gwf status
pixi run gwf run
```

The steps (see the module's
[outputs page](https://munch-group.github.io/itrails/)): `vcf2maf` writes a
MAF from the first haplotype of each sample, `split` cuts it into 2 Mb
windows, `optimize` fits the model, `viterbi` and `posterior` decode each
window, and `concat` joins them. Everything lands in
`steps/itrails/baboons/`, where `notebooks/notebook.ipynb` reads it.

## Open issues

Found when this project was made from the earlier attempt (September 2026,
in the itrails repository; copies of those files are in
`../itrails-baboons-wip-2026-12-20/`):

- **The VCF.** The September run failed in vcf2maf with
  `gzip.BadGzipFile: Not a gzipped file (b'##')`: the file read as gzip at
  first and then as plain text, as when uncompressed lines follow a gzip
  stream. Check it with `bgzip -t` (or `gzip -t`); recompress it with
  `bgzip` if needed, and point `vcf:` at the good copy.
- **Contig names.** The reference's only contig is named
  `ANCESTOR_for_chromosome:Panu_3.0:20:1:72050622:1`; the VCF's chromosome is
  probably `chr20` or `20`. vcf2maf writes the VCF's alleles onto the
  reference by contig name, so they must agree: rename the FASTA header
  (and re-index), or use the Panu 3.0 chromosome 20 sequence itself.
- **The config.** `config/baboons.yaml` keeps the great-ape example's
  parameter ranges and `n_iter: 100`; check them for baboons before a real
  run. Its `species_list` is the four samples (the test checks this).

## Changing it

- **Settings**: edit `analyses.yml` or `config/baboons.yaml`, commit, and
  run `pixi run gwf status` to see what reruns. The workflow refuses to run
  with uncommitted changes (`GWF_ALLOW_DIRTY=1` overrides, and is recorded).
- **The itrails version**: the submodule is at itrails v1.0.0. A new
  itrails release is made in the itrails repository (`pixi run release
  minor`, then push `main`: its CI makes the release vX.Y.Z). To move the
  submodule to it:

  ```bash
  cd modules/itrails && git fetch --tags && git checkout vX.Y.Z && cd ../..
  pixi run install-envs
  pixi run gwf status     # what the update makes rerun
  git commit -am "Use itrails vX.Y.Z"
  ```

  In a walls box git cannot fetch from GitHub: fetch the release commit
  from the local itrails checkout instead, with the command `pixi run
  release` printed there:
  `cd modules/itrails && git fetch ../../../itrails main && git checkout <commit> && cd ../..`
- `workflow.py`, `_gwfmodule.py` and `.gwfconf.json` belong to the template:
  after an itrails update, replace them with the copies in `modules/itrails`
  rather than editing them.

Check after changes: `pixi run test`.
