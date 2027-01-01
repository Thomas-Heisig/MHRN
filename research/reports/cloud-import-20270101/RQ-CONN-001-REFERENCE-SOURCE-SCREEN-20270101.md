# RQ-CONN-001: prospective reference source screen (2027-01-01)

Status: source reconnaissance only; no dataset download, no run, no evidence promotion or preregistration approval.

## Primary-source candidates
- Shiu et al., Nature 634, 210–219 (2024), DOI 10.1038/s41586-024-07763-9: https://www.nature.com/articles/s41586-024-07763-9 . The published model is a connectome-constrained leaky integrate-and-fire simulation, using network weights from synapse counts and predicted neurotransmitters, not a reconstruction of actual biological spike trajectories.
- Authors’ source: https://github.com/philshiu/Drosophila_brain_model . The MIT software license does not establish a license for separate datasets. Match the precise original FlyWire snapshot/version and original code revision, rather than silently selecting the latest connectome.
- Authors’ published simulation results: https://edmond.mpdl.mpg.de/dataset.xhtml?persistentId=doi:10.17617/3.CZODIW . The article confirms this deposit, but the dataset metadata, exact version, file list, sizes, checksums and license could not be retrieved via web. It is not yet a validated input fixture.
- FlyWire official publishing guidance: https://flywire.ai/guidelines . Public-release data is CC BY-NC 4.0; latest public release listed as 783 (October 2023). Keep the original data and derived data license/provenance separate from MIT project code. Verify the rights of the exact archived snapshot and reference artifacts independently.

## What must be fixed before running
1. Select the biological graph subset and its original neuron identifiers independently of results. Bind original source versions, hashes, extraction rule, edge counts and neurotransmitter uncertainty in the existing provenance schema. Avoid whole-brain download on the constrained local workstation until sizes and licenses are known.
2. Define exact source LIF dynamics, time step, delays, sign, units, reset, refractory, stimulus schedule and initial conditions from the pinned source. A matched reference needs independent Brian2 results for the same graph and input sequence; published full-brain traces cannot serve as reference for an induced subgraph when omitted connections change its inputs. Either reproduce boundary spike input or run the reference on the same induced graph. Distinguish external independent implementation from external peer replication.
3. Current canonical MHRN Synapse is nonnegative; an inhibitory label is not evidence that native transmission is signed. Review explicit signed-event semantics and CPU/CUDA/persistence contracts before claiming matched excitatory/inhibitory LIF behavior. Do not silently substitute an Izhikevich variant for the reference model.
4. Freeze matched reference, weight shuffle, transmitter sensitivity and Izhikevich variant conditions, holdout and metric before any measured run. Existing three-seed draft is exploratory, not confirmatory. Record actual source and full artifact digest and preserve negative outcomes.

Conclusion: the source family is promising, but RQ-CONN-001 remains blocked. Candidate source and adapter availability do not close the protocol; license and matched reference outcomes remain prerequisites. No scientific result was produced by this screen.
