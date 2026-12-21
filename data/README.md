# data

Small input files the project commits: sample tables, configuration
tables, region lists. Large data (sequencing reads, VCFs, alignments) stays
outside the repository, on the cluster's project folders, and analyses.yml
refers to it by path; or a module downloads it, with checksums.

Here: `papio_anubis_ancestor_20.fa` and its `.fai`, the reference (73 MB,
git-ignored; see README.md, "Setting up"). The workflow reads the windows
from the `.fai`, so it must exist before the workflow is defined.
