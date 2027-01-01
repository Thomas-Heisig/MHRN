from copy import deepcopy
import pytest
from src.playground.signal_gate_graph import compile_graph, example_graph, example_frame, run_reference, catalog

def test_example_actual_signals_and_delay():
    g=example_graph()
    r=compile_graph(g)
    assert r["gate_count"]==len(g["gates"])
    assert sum(x["delay_ticks"] for x in r["dependencies"])==9
    t=run_reference(g,[example_frame()]*6)
    assert t["traces"][0]["outputs"]["cluster.output"]==0
    assert t["traces"][2]["outputs"]["cluster.output"]==200
    assert t["traces"][3]["signals"]["S7.weighted"]==-3
    assert t==run_reference(g,[example_frame()]*6)
    assert not t["scientific_evidence"]

def test_cycle_invalid_and_weights_effect():
    g=example_graph()
    broken=deepcopy(g)
    broken["gates"][0]["inputs"][0]="N1.index"
    with pytest.raises(ValueError,match="cycle"):
        compile_graph(broken)
    f=example_frame(); f["w1"]=f["w2"]=0
    assert all(t["outputs"]["cluster.output"]==0 for t in run_reference(g,[f]*6)["traces"])

def test_real_interpolation():
    graph={"inputs":["x"],"gates":[{"id":"out","op":"G_GATHER","phase":"evaluation","group":"lut","inputs":["x"],"params":{"table":[0,200],"interpolate":True}}],"outputs":["out"]}
    assert run_reference(graph,[{"x":0.25}])["traces"][0]["outputs"]["out"]==50
    graph["gates"][0]["params"]["interpolate"]=False
    with pytest.raises(ValueError,match="noninteger"):
        run_reference(graph,[{"x":0.25}])

def test_catalog_no_unimplemented_cuda_claims():
    assert len(catalog()["operations"])==23
    assert sum(x["cpu_reference"] for x in catalog()["operations"])==19
    assert not compile_graph(example_graph())["cuda_verified"]
