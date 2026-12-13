# Optimal completion of partially labeled trees

[Paper](paper.pdf) · [TeX](paper.tex) · [Changelog](CHANGELOG.md)

We characterize graceful completion of a connected rainbow tree with all old labels fixed and minimize all increasing convex costs of the parent radii.

The minimum upper endpoint is computable in linear time. Its universal bound 2b−1 is sharp for every maximum old rank b ≥ 3. Checks cover 117,749 inputs and 994,340 endpoint tests.

## Reproduction

Use Tectonic and Python 3.10 or later with assertions enabled.

~~~powershell
tectonic paper.tex
python verify_sorted_vacancies.py
python endpoint.py
~~~

## Credits and research support

Akram Younso, project director and [contact](mailto:AkramYounso@protonmail.com). AI agents developed the proofs, drafted the paper and ran the checks. The computations test specific claims and do not certify the full proof.

We invite AI research laboratories to support further mathematical work with model access and computing time, particularly for formal verification. Please contact Akram Younso to discuss support.

The manuscript and TeX source use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
