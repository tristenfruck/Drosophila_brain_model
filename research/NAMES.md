# Name check, 2026-12-22

The same cell types have different names in different papers. Source: `flywireType`, `type` and `synonyms` columns of the public
male CNS v1.0 body annotations (gs://flyem-male-cns), transmitters from its neurotransmitter file.

| Here | FlyWire | Male CNS | Male CNS transmitter (type confidence) |
|---|---|---|---|
| Scapula, first brake | CB0219 | GNG087, listed as "Shiu 2022: Scapula" | glutamate (77%) |
| Second brake | CB0480 | GNG115 | GABA (85%) |
| Whisker | CB0618 | GNG213 | glutamate (80%) |
| Partner 1 | CB0036 | GNG589 | glutamate (70%) |
| Partner 2 | CB0585 | GNG500 | glutamate (66%) |
| Phantom | CB0062 | GNG229, listed as "Shiu 2022: Phantom" | GABA (78%) |

- This confirms that neuron 720575940624600840 is Scapula. We had matched it only by wiring.
- All types are also found in a second fly (the male), with the transmitter types our result needs. FlyWire's own confidence for
  CB0480 was only 43 to 45%. We have not checked whether their connections match in that fly.
- Searching Europe PMC for GNG115, GNG213, GNG589 and GNG500 (with "Drosophila"), and for CB0480, found no paper on these neurons. The
  2025 taste-feeding connectome preprint (10.1101/2025.08.25.671814) does not name them in its main text.

**Not covered:** supplementary tables and figures, papers that are not open access (including the 2026 Cell version of that preprint
and Cell Reports 2024, 10.1016/j.celrep.2024.114782), and names used only in fly-line collections. We do not claim to be first.
