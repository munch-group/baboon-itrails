"""
Checks of the project's workflow: that analyses.yml defines it as intended
and that the iTRAILS config fits the analysis. Nothing runs, and the large
data files are not needed (a stand-in FASTA index is written). Run with
`pixi run test`.
"""

import sys
import warnings
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT))

# The contig line of data/papio_anubis_ancestor_20.fa.fai
FAI = "ANCESTOR_for_chromosome:Panu_3.0:20:1:72050622:1\t72050622\t50\t100\t101\n"


def _helpers():
    import importlib.util
    spec = importlib.util.spec_from_file_location("_test_gwfmodule", ROOT / "_gwfmodule.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gm = _helpers()
CONFIG = yaml.safe_load((ROOT / "analyses.yml").read_text())
ANALYSIS = CONFIG["modules"]["itrails"]["analyses"][0]


@pytest.fixture(scope="module")
def workflow(tmp_path_factory):
    """The project's workflow, defined in a temporary folder."""
    if not (ROOT / "modules/itrails/itrails_workflow.py").exists():
        pytest.skip("modules/itrails is not checked out: git submodule update --init")
    tmp = tmp_path_factory.mktemp("project")
    (tmp / "data").mkdir()
    (tmp / "data/ref.fa").write_text("")
    (tmp / "data/ref.fa.fai").write_text(FAI)
    config = yaml.safe_load((ROOT / "analyses.yml").read_text())
    module = config["modules"]["itrails"]
    module["path"] = str(ROOT / "modules/itrails")
    module["analyses"][0]["fasta"] = "data/ref.fa"
    module["analyses"][0]["config"] = str(ROOT / "config/baboons.yaml")
    (tmp / "analyses.yml").write_text(yaml.safe_dump(config))
    with warnings.catch_warnings(), pytest.MonkeyPatch.context() as mp:
        warnings.simplefilter("ignore")
        mp.setenv(gm.ALLOW_DIRTY_VAR, "1")  # tests run on uncommitted work
        gwf, targets = gm.workflow_from_yaml(tmp / "analyses.yml")
    return gwf, targets


def test_workflow_is_defined(workflow):
    gwf, targets = workflow
    steps = targets["itrails"]
    assert len(steps["vcf2maf"]) == 1
    # chromosome 20 (72 Mb) in 2 Mb windows
    assert len(steps["viterbi"]) == 37
    assert all(t.name.startswith("itrails_") for t in gwf.targets.values())
    root = Path(gwf.working_dir)
    outputs = {str(Path(p).relative_to(root)) for t in gwf.targets.values()
               for p in t.flattened_outputs()}
    # where notebooks/notebook.ipynb looks for results
    assert "steps/itrails/baboons/concat/baboons.viterbi.csv" in outputs
    assert "steps/itrails/baboons/concat/baboons.posterior.csv" in outputs


def test_config_species_are_the_samples():
    config = yaml.safe_load((ROOT / ANALYSIS["config"]).read_text())
    assert config["settings"]["species_list"] == ANALYSIS["samples"]


def test_index_matches_the_reference():
    fai = ROOT / "data/papio_anubis_ancestor_20.fa.fai"
    if not fai.exists():
        pytest.skip("data/papio_anubis_ancestor_20.fa.fai is not here (not in git)")
    assert fai.read_text() == FAI
