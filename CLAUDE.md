# baboon-itrails

iTRAILS on phased baboon genomes, as a gwf parent project of the itrails
module. README.md describes it for people (including the open issues to
fix before a real run); this file adds what an agent needs.

Never `git push` branches or tags, and never create releases: Kasper does
that. Give the commands instead.

## Layout

- `analyses.yml`: one module, `itrails` (`path: modules/itrails`, a git
  submodule of munch-group/itrails), `output_dir: steps/itrails`, one
  analysis `baboons` starting from a phased VCF (`vcf`, `fasta`, `samples`,
  `config`, `window_size`). The module's keys: SCHEMA in
  `modules/itrails/itrails_workflow.py`.
- `config/baboons.yaml`: the iTRAILS config; `settings.species_list` must
  equal the analysis' `samples` (vcf2maf names MAF sequences after samples).
- `workflow.py`, `_gwfmodule.py`, `.gwfconf.json`: the template's files,
  identical to the copies in `modules/itrails`. Do not edit them here.
- `data/papio_anubis_ancestor_20.fa(.fai)`: git-ignored. The module derives
  the windows from the `.fai` when the workflow is defined, so it must exist.
- The VCF is an absolute path under /faststorage/project/baboondiversity,
  which a walls box does not mount: `gwf status` cannot define the workflow
  in the box (gwf refuses missing inputs). `pixi run test` defines it in a
  temporary folder with a stand-in `.fai` and needs neither file.
- `notebooks/notebook.ipynb` reads `../steps/itrails/*/`; it imports
  `utils.py` and `trio_tree.py` from its folder.
- `pixi.toml`: the default environment defines the workflow, runs the tests
  and the notebook; jobs run in the itrails module's `tool` environment
  (`pixi run install-envs`).

## History

Made on 2026-12-20 from Kasper's uncommitted baboon attempt in the itrails
repository (copies in ../itrails-baboons-wip-2026-12-20/), when itrails moved
onto the munch-group-tool template. Not yet on GitHub.

## Checks

    pixi run test
