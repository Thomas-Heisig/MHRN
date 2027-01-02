// Read-only, run-bound summaries for the Playground. A missing measurement is
// not zero, and no UI metric promotes an exploratory run to scientific evidence.
export function describePlaygroundRun(result, language = "de") {
  const de = language === "de";
  const l = (german, english) => (de ? german : english);
  const number = (value, digits = 2, suffix = "") =>
    typeof value === "number" && Number.isFinite(value)
      ? new Intl.NumberFormat(de ? "de-DE" : "en-US", {
          maximumFractionDigits: digits,
        }).format(value) + suffix
      : l("Nicht gemessen", "Not measured");
  const percentage = (value) =>
    typeof value === "number" && Number.isFinite(value)
      ? number(value * 100, 1, " %")
      : l("Nicht gemessen", "Not measured");
  const raw = (value) =>
    typeof value === "string" && value.trim()
      ? value
      : l("Nicht ausgewiesen", "Not reported");
  const r = result ?? {};
  const analysis = r.analysis ?? {};
  const m = r.metrics ?? {};
  const time = analysis.spike_time ?? {};
  const network = analysis.network ?? {};
  const dims = analysis.dimensionality ?? {};
  const plasticity = analysis.plasticity ?? {};
  const performance = analysis.performance ?? {};
  const learning = r.behavioral_learning;
  const cue = r.cue_decoding;
  const sections = [
    {
      id: "pg-analysis-spike",
      title: l("Aktivität und Zeit", "Activity and time"),
      notes: l("Simulationszeit ist nicht reale Rechenzeit.", "Simulation time is not wall-clock computation time."),
      rows: [
        [l("Spikes gesamt", "Total spikes"), number(m.total_spikes, 0)],
        [l("Aktive Neuronen", "Active neurons"), percentage(m.active_fraction)],
        [l("Mittlere Feuerrate", "Mean firing rate"), number(m.mean_rate_hz, 2, " Hz")],
        [l("Erste Spike-Latenz", "First spike latency"), number(time.first_spike_latency_ms, 2, " ms")],
        [l("Mittleres Spike-Intervall", "Mean inter-spike interval"), number(time.isi_mean_ms, 2, " ms")],
        [l("Dominante Frequenz", "Dominant frequency"), number(time.dominant_frequency_hz, 2, " Hz")],
      ],
    },
    {
      id: "pg-analysis-network",
      title: l("Netzwerk und Geometrie", "Network and geometry"),
      notes: l("Strukturkennzahlen belegen weder Lernerfolg noch Überlegenheit der Topologie.", "Structural metrics do not establish learning success or topology superiority."),
      rows: [
        [l("Neuronen", "Neurons"), number(r.topology?.neuron_count, 0)],
        [l("Synapsen / Kanten", "Synapses / edges"), number(r.topology?.edge_count, 0)],
        [l("Koordinatendimensionen", "Coordinate dimensions"), number(dims.coordinate_dimensions, 0)],
        [l("Effektive Dimension", "Effective dimensions"), number(dims.effective_dimensionality, 2)],
        [l("Größte verbundene Komponente", "Largest connected component"), percentage(network.largest_component_fraction)],
        [l("Clusterkoeffizient", "Clustering coefficient"), number(network.clustering_coefficient, 3)],
      ],
    },
    {
      id: "pg-analysis-plasticity",
      title: l("Plastizität und Rechenaufwand", "Plasticity and computation"),
      notes: l("Gewichtsänderungen allein sind kein Nachweis einer gelernten Funktion.", "Weight changes alone do not demonstrate a learned function."),
      rows: [
        [l("Potenzierte Verbindungen", "Potentiated connections"), percentage(plasticity.potentiated_fraction)],
        [l("Abgeschwächte Verbindungen", "Depressed connections"), percentage(plasticity.depressed_fraction)],
        [l("Mittlere Gewichtsänderung", "Mean weight change"), number(plasticity.weight_change_mean, 3)],
        [l("Strukturänderungen + / −", "Structural changes + / −"), `${number(plasticity.structural_edges_added, 0)} / ${number(plasticity.structural_edges_removed, 0)}`],
        [l("Rechenzeit", "Wall time"), number(performance.runtime_seconds, 3, " s")],
        [l("Simulierte Dauer", "Simulated duration"), number(performance.simulated_seconds ?? m.duration_s, 3, " s")],
        [l("Neuron-Updates pro Sekunde", "Neuron updates per second"), number(performance.neuron_updates_per_second, 0, " /s")],
      ],
    },
    {
      id: "pg-analysis-io",
      title: l("Signale, Decoder und Verhalten", "Signals, decoder and behavior"),
      notes: l("Zielreiz, Decoder und Policy sind getrennt. Es wird kein autonomer neuronaler Lernerfolg behauptet.", "Target cue, decoder and policy are separate. No autonomous neuronal learning success is claimed."),
      rows: [
        [l("Modalität", "Modality"), raw(r.neural_io?.modality)],
        [l("Decoder-Status", "Decoder status"), raw(cue?.status)],
        [l("Decoder-Trefferrate", "Decoder accuracy"), percentage(cue?.accuracy)],
        [l("Testepisoden", "Test episodes"), number(cue?.test_episodes, 0)],
        [l("Mehrheitsbaseline", "Majority baseline"), percentage(cue?.majority_baseline)],
        [l("Policy-Updates", "Policy updates"), number(learning?.policy_updates, 0)],
        [l("Erfolg bewerteter Aktionen", "Success of evaluated actions"), percentage(learning?.success_fraction)],
      ],
    },
  ];
  return sections;
}

