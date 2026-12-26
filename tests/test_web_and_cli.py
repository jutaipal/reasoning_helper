"""Integration tests for FastAPI endpoints and Click CLI commands (stdlib HTTP, no httpx required)."""

from __future__ import annotations

import json
import socket
import threading
import time
import urllib.request
from pathlib import Path

import uvicorn
from click.testing import CliRunner

from reasoning_checker.cli import main as cli_main
from reasoning_checker.web.app import create_app


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _http_get(url: str) -> tuple[int, str]:
    with urllib.request.urlopen(url, timeout=5) as resp:
        return resp.status, resp.read().decode("utf-8")


def _http_post_json(url: str, payload: dict) -> tuple[int, dict]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def _http_post_multipart(url: str, files: list[tuple[str, bytes, str]]) -> tuple[int, dict]:
    boundary = "----ReasoningCheckerTestBoundary7MA4YWxkTrZu0gW"
    chunks: list[bytes] = []
    for filename, content, mime in files:
        chunks.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="files"; filename="{filename}"\r\n'
            f"Content-Type: {mime}\r\n\r\n".encode("utf-8")
        )
        chunks.append(content)
        chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(chunks)
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def test_web_api_endpoints_and_multifile_upload() -> None:
    port = _free_port()
    config = uvicorn.Config(create_app(), host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    base = f"http://127.0.0.1:{port}"
    # Wait for server startup
    for _ in range(40):
        try:
            status, _ = _http_get(f"{base}/api/health")
            if status == 200:
                break
        except Exception:
            time.sleep(0.05)

    try:
        status, html = _http_get(f"{base}/")
        assert status == 200
        assert "Reasoning Helper" in html

        status, health_raw = _http_get(f"{base}/api/health")
        assert status == 200
        assert json.loads(health_raw)["catalog_count"] == 41

        status, cat_raw = _http_get(f"{base}/api/catalog?q=pseudoreplication")
        assert status == 200
        assert any(m["id"] == "F13" for m in json.loads(cat_raw)["modes"])

        status, ex_raw = _http_get(f"{base}/api/examples")
        assert status == 200
        examples = json.loads(ex_raw)["examples"]
        assert len(examples) >= 4

        # Check manuscript example
        status, data = _http_post_json(
            f"{base}/api/check",
            {"text": examples[0]["text"], "title": examples[0]["title"], "config": {"provider": "heuristic"}},
        )
        assert status == 200
        found_ids = {f["failure_mode_id"] for f in data["findings"]}
        assert {"F15", "F09", "F16"}.issubset(found_ids)

        # Check clean control example -> 0 false alarms
        clean_ex = [e for e in examples if e["id"] == "clean_control"][0]
        status, clean_data = _http_post_json(
            f"{base}/api/check",
            {"text": clean_ex["text"], "title": clean_ex["title"], "config": {"provider": "heuristic"}},
        )
        assert status == 200
        assert len(clean_data["findings"]) == 0

        # Multi-file upload (paper + code)
        status, up_data = _http_post_multipart(
            f"{base}/api/ingest",
            [
                ("paper.md", b"# Results\nAUC was 0.95 across patients (patient_id).", "text/markdown"),
                ("train.py", b"X = StandardScaler().fit_transform(X)\ntrain_test_split(X, y)\n", "text/x-python"),
            ],
        )
        assert status == 200
        assert up_data["document_kind"] == "code_and_text"
        assert "=== FILE: train.py ===" in up_data["text"]
    finally:
        server.should_exit = True
        thread.join(timeout=3)


def test_cli_check_catalog_and_benchmark(tmp_path: Path) -> None:
    runner = CliRunner()

    sample = tmp_path / "draft.md"
    sample.write_text(
        "# Draft\n## Methods\nWe ran an observational study.\n## Discussion\nFactor A causes outcome B.\n",
        encoding="utf-8",
    )

    out_html = tmp_path / "report.html"
    res_check = runner.invoke(cli_main, ["check", str(sample), "--format", "html", "-o", str(out_html)])
    assert res_check.exit_code == 0, res_check.output
    assert out_html.is_file()
    assert "F15" in out_html.read_text(encoding="utf-8")

    res_json = runner.invoke(cli_main, ["check", str(sample), "--format", "json"])
    assert res_json.exit_code == 0, res_json.output
    parsed = json.loads(res_json.output)
    assert any(f["failure_mode_id"] == "F15" for f in parsed["findings"])

    res_cat = runner.invoke(cli_main, ["catalog", "--layer", "discovery"])
    assert res_cat.exit_code == 0
    assert "F34" in res_cat.output

    res_bench = runner.invoke(cli_main, ["benchmark", "--provider", "heuristic"])
    assert res_bench.exit_code == 0, res_bench.output
    assert "Clean specificity:   100.0%" in res_bench.output
