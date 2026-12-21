# baboon-itrails

iTRAILS on phased baboon genomes, as a gwf parent project of the itrails
module. An analysis project made from the munch-group project template: a
gwf workflow of analysis modules (`analyses.yml`, git submodules in
`modules/`), notebooks that analyse the results, and a Quarto site.
README.md describes it for people (the layout, the daily commands, and the
open issues to fix before a real run); this file adds what an agent needs.

Never `git push` branches or tags, and never create releases: Kasper does
that. Give the commands instead.

- `analyses.yml`: the workflow. Each section under `modules` uses one
  module; its settings are documented in the module
  (`modules/NAME/docs/configuration.qmd`, its `SCHEMA`). `@module:step...`
  strings refer to outputs of modules listed earlier.
- Analyses belong in modules, not in this repository: prefer an existing
  module (the munch-group modules); a new analysis becomes a new module made
  from munch-group-tool, or, when it is specific to this project, a
  `<name>_workflow.py` at the root listed with `path: .` (see the
  munch-group-tool docs, "Use as a submodule").
- Change a module in its own repository, release it, then move the
  submodule to the new tag here. Never commit changes inside `modules/`.
- `workflow.py`, `_gwfmodule.py`, `.gwfconf.json`, `tools/`,
  `.github/workflows/`: owned by the template; they change only with
  `copier update` (the weekly template-update pull request).
- Notebooks: run them with `pixi run notebooks`; Quarto shows saved outputs.
  Read results from `steps/` with paths relative to `notebooks/`.
- `pixi run test` checks that analyses.yml defines the workflow; run it,
  and `pixi run lint`, after changes. `pixi run gwf status` shows what would
  run. Do not start `gwf run` unless asked.
- Releases: `pixi run release minor` commits the version; pushing main
  makes CI tag it. Never edit the version in pixi.toml by hand.
- In a walls box: push with `walls push main`; `pixi run add-module NAME
  --from PATH` adds a module from a local checkout.

## This project

- `analyses.yml`: one module, `itrails` (`path: modules/itrails`, a git
  submodule of munch-group/itrails), `output_dir: steps/itrails`, one
  analysis `baboons` starting from a phased VCF (`vcf`, `fasta`, `samples`,
  `config`, `window_size`). The module's keys: SCHEMA in
  `modules/itrails/itrails_workflow.py`.
- `config/baboons.yaml`: the iTRAILS config; `settings.species_list` must
  equal the analysis' `samples` (vcf2maf names MAF sequences after samples).
- `workflow.py`, `_gwfmodule.py`, `.gwfconf.json`: the template's files
  (munch-group-project, the same as munch-group-tool's, so identical to the
  copies in `modules/itrails` when the templates are at matching versions).
- `data/papio_anubis_ancestor_20.fa(.fai)`: git-ignored. The module derives
  the windows from the `.fai` when the workflow is defined, so it must exist.
- The VCF is an absolute path under /faststorage/project/baboondiversity,
  which a walls box does not mount: `gwf status` cannot define the workflow
  in the box (gwf refuses missing inputs). `pixi run test` defines it in a
  temporary folder with a stand-in `.fai` and needs neither file
  (`test/test_project.py`; the template's `test/test_workflow.py` only
  checks that the submodule is checked out).
- `notebooks/notebook.ipynb` reads `../steps/itrails/*/`; it imports
  `utils.py` and `trio_tree.py` from its folder.
- `pixi.toml`: the default environment defines the workflow, runs the tests,
  lint, the notebook and the site (`pixi run docs`); jobs run in the itrails module's `tool` environment
  (`pixi run install-envs`).

## History

Made on 2026-12-20 from Kasper's uncommitted baboon attempt in the itrails
repository (copies in ../itrails-baboons-wip-2026-12-20/), when itrails moved
onto the munch-group-tool template. Moved onto the munch-group-project
template (v1.0.0) on 2026-12-21. The repository is private: its GitHub
Pages site stays off (the "Render and Publish" workflow cannot deploy until
it is switched on).

## Checks

    pixi run lint
    pixi run test
