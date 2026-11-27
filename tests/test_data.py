"""Download, data contract and the results file."""

import hashlib
import json
import re
import threading
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler

import pandas as pd
import pytest
from make_sample_dataco import make_sample

import data_loader
import download_data
import results


@pytest.fixture(scope="module")
def sample_csv(tmp_path_factory):
    path = tmp_path_factory.mktemp("raw") / "DataCoSupplyChainDataset.csv"
    make_sample().to_csv(path, index=False, encoding="latin1")
    return path


def test_the_sample_file_meets_the_contract(sample_csv):
    df = data_loader.load_raw(sample_csv)
    assert {"Shipping Mode", "Late_delivery_risk"} <= set(df.columns)


@pytest.mark.parametrize(
    ("break_it", "message"),
    [
        (lambda d: d.drop(columns=["Market"]), "missing columns: ['Market']"),
        (lambda d: d.assign(**{"Order Region": None}), "null values in 'Order Region'"),
        (lambda d: d.replace({"Shipping Mode": {"Same Day": "Drone"}}), "unknown shipping modes"),
        (lambda d: d.assign(**{"Days for shipment (scheduled)": 3}), "fixed promise"),
        (lambda d: d.assign(Late_delivery_risk=2), "outside {0, 1}"),
        (lambda d: d.assign(**{"Delivery Status": "Late delivery"}), "disagrees"),
        (lambda d: d.assign(**{"order date (DateOrders)": "2018-01-31"}), "not in M/D/YYYY"),
    ],
)
def test_a_broken_file_stops_the_analysis(sample_csv, tmp_path, break_it, message):
    broken = tmp_path / "broken.csv"
    break_it(pd.read_csv(sample_csv, encoding="latin1")).to_csv(broken, index=False)
    with pytest.raises(data_loader.DataContractError, match=re.escape(message)):
        data_loader.load_raw(broken)


def serve(folder):
    server = HTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(folder)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def test_download_verifies_the_checksum_and_never_leaves_a_bad_file(tmp_path, monkeypatch):
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    (tmp_path / "srv").mkdir()
    (tmp_path / "srv" / "f.csv").write_bytes(b"a,b\n1,2\n")
    good = hashlib.sha256(b"a,b\n1,2\n").hexdigest()
    server = serve(tmp_path / "srv")
    url = f"http://127.0.0.1:{server.server_port}/f.csv"
    out = tmp_path / "out" / "data.csv"
    with pytest.raises(ValueError, match="checksum mismatch"):
        download_data.download(out, url, "0" * 64)
    assert not out.exists() and not out.with_name("data.csv.part").exists()
    assert download_data.download(out, url, good).read_bytes() == b"a,b\n1,2\n"
    server.shutdown()
    assert download_data.download(out, url, good) == out  # verified file: no second download


def test_record_merges_modules_and_writes_plain_numbers(tmp_path):
    import numpy as np

    path = tmp_path / "results.json"
    results.record("module1", path, ate=np.float64(1.98765432), pairs=np.int64(10))
    results.record("module2", path, c_index=0.69)
    results.record("module1", path, ate=2.0)
    assert json.loads(path.read_text()) == {"module1": {"ate": 2.0}, "module2": {"c_index": 0.69}}


def test_check_results_tolerances():
    import importlib.util
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "scripts" / "check_results.py"
    spec = importlib.util.spec_from_file_location("check_results", path)
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    committed = {
        "module1_causal": {"ate_days": 1.99, "max_abs_smd_after": 0.03},
        "module3_forecast": {"prophet_interval_coverage": 0.9333},
    }
    close = {
        "module1_causal": {"ate_days": 1.995, "max_abs_smd_after": 0.08},
        "module3_forecast": {"prophet_interval_coverage": 0.9667},
    }
    assert check.compare(committed, close) == []
    far = {
        "module1_causal": {"ate_days": 2.2, "max_abs_smd_after": 0.12},
        "module3_forecast": {"prophet_interval_coverage": 0.8667},
    }
    assert len(check.compare(committed, far)) == 3
