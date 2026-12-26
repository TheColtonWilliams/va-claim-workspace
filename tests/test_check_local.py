"""Tests for the check of an AI model on this computer, against a stand-in server on 127.0.0.1."""

import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_local.py"
LOCAL = {"name": "small:9b", "model": "small:9b", "size": 6_600_000_000}
SHOW = {"capabilities": ["completion", "tools", "vision"],
        "details": {"parameter_size": "9.7B", "quantization_level": "Q4_K_M"}}
GENERATE = {"response": "ready", "eval_count": 20, "eval_duration": 2_000_000_000,
            "prompt_eval_count": 900, "prompt_eval_duration": 9_000_000_000}


@pytest.fixture
def server():
    """A pretend Ollama. Change server.answers to change what it says. server.seen lists the requests."""
    answers = {"/api/version": {"version": "0.40.26"}, "/api/tags": {"models": [dict(LOCAL)]},
               "/api/status": {"cloud": {"disabled": True, "source": "env"}}, "/api/show": dict(SHOW),
               "/api/generate": dict(GENERATE),
               "/api/ps": {"models": [{"name": "small:9b", "context_length": 64000, "size": 9_000_000_000,
                                       "size_vram": 9_000_000_000}]}}
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def answer(self):
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length).decode() if length else ""
            seen.append((self.path, body))
            reply = answers.get(self.path)
            self.send_response(200 if reply is not None else 404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(reply if reply is not None else {"error": "not found"}).encode())
        do_GET = do_POST = answer

        def log_message(self, *args):
            pass

    httpd = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    httpd.answers, httpd.seen = answers, seen
    httpd.url = f"http://127.0.0.1:{httpd.server_address[1]}"
    yield httpd
    httpd.shutdown()


def check(*args, env=None):
    clean = {k: v for k, v in os.environ.items()
             if not k.endswith(("_API_KEY", "_AUTH_TOKEN", "_BASE_URL", "_API_BASE")) and k != "OLLAMA_HOST"}
    clean.update(env or {})
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True,
                          encoding="utf-8", env=clean)


def test_a_ready_setup_passes_and_does_not_promise_more_than_it_checked(server):
    result = check("--host", server.url)
    assert result.returncode == 0, result.stdout
    assert "Ready" in result.stdout and "holds 64,000 tokens" in result.stdout
    assert "It can call tools" in result.stdout and "cloud features are off" in result.stdout
    assert "small model (9.7B)" in result.stdout and "sorting records only" in result.stdout
    assert "It cannot see which model your AI tool is set to use" in result.stdout
    assert "The model that will read your files" not in result.stdout
    assert "on this computer (small:9b through Ollama, checked " in result.stdout


def test_only_a_few_words_of_its_own_are_sent_to_the_model(server):
    check("--host", server.url)
    sent = [json.loads(body) for path, body in server.seen if path == "/api/generate"]
    assert len(sent) == 1 and sent[0]["prompt"].endswith("Answer with the one word: ready")
    words = sent[0]["prompt"].split("\n")[0].split()
    assert words[:2] == ["Test", "run"] and words[2].rstrip(".").isdigit()
    assert set(words[3:]) <= set(
        "This is line of a plain test passage with nothing in it.".split()) | {str(n) for n in range(1, 61)}
    assert "num_ctx" not in sent[0].get("options", {})        # the context in use must be the server's own


@pytest.mark.parametrize("address", ["http://192.0.2.10:11434", "10.1.2.3", "http://127.0.0.1@192.0.2.10/",
                                     "127.0.0.1:abc", "http://user:hunter2@:11434", "ftp://127.0.0.1"])
def test_an_address_that_is_not_this_computer_is_refused(address):
    result = check("--host", address)
    assert result.returncode == 1 and "is not this computer" in result.stdout
    assert "Nothing was sent anywhere" in result.stdout and "Traceback" not in result.stderr
    assert "hunter2" not in result.stdout + result.stderr
    by_variable = check(env={"OLLAMA_HOST": address})
    assert by_variable.returncode == 1 and "is not this computer" in by_variable.stdout


def test_the_address_forms_that_mean_this_computer_are_accepted():
    sys.path.insert(0, str(SCRIPT.parent))
    import check_local
    assert check_local.local_base("localhost:11434") == "http://127.0.0.1:11434"
    assert check_local.local_base(":11434") == "http://127.0.0.1:11434"
    assert check_local.local_base("0.0.0.0") == "http://127.0.0.1:11434"
    assert check_local.local_base("::1") == "http://[::1]:11434"
    assert check_local.local_base("[::1]:1234") == "http://[::1]:1234"
    assert check_local.local_base("192.0.2.10") is None


def test_a_redirect_is_never_followed(server):
    """A server on this computer must not be able to send the check anywhere else."""
    elsewhere_seen = []

    class Elsewhere(BaseHTTPRequestHandler):
        def do_GET(self):
            elsewhere_seen.append(self.path)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"version": "9"}')
        do_POST = do_GET

        def log_message(self, *args):
            pass

    class Redirector(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(302)
            self.send_header("Location", f"http://127.0.0.1:{other.server_address[1]}/api/version")
            self.end_headers()
        do_POST = do_GET

        def log_message(self, *args):
            pass

    other = HTTPServer(("127.0.0.1", 0), Elsewhere)
    front = HTTPServer(("127.0.0.1", 0), Redirector)
    for httpd in (other, front):
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        result = check("--host", f"http://127.0.0.1:{front.server_address[1]}")
    finally:
        other.shutdown()
        front.shutdown()
    assert result.returncode == 1 and elsewhere_seen == []
    assert "No model server answered" in result.stdout


def test_a_model_the_server_calls_remote_is_not_loaded_or_called_local(server):
    server.answers["/api/show"] = dict(SHOW, remote_host="https://ollama.com")
    result = check("--host", server.url)
    assert result.returncode == 1 and "runs on another computer" in result.stdout
    assert "small:9b is on this computer" not in result.stdout and "Ready" not in result.stdout
    assert not [1 for path, _ in server.seen if path == "/api/generate"]


def test_a_short_name_is_never_matched_to_a_different_model(server):
    result = check("--host", server.url, "--model", "small")
    assert result.returncode == 1 and "Give the whole name" in result.stdout
    server.answers["/api/tags"]["models"] = [{"name": "small:latest"}]
    server.answers["/api/ps"]["models"][0]["name"] = "small:latest"
    full = check("--host", server.url, "--model", "small")
    assert full.returncode == 0 and "small:latest runs on this computer" in full.stdout
    sent = [json.loads(body)["model"] for path, body in server.seen if path in ("/api/show", "/api/generate")]
    assert set(sent) == {"small:latest"}


def test_another_models_context_is_never_borrowed(server):
    server.answers["/api/ps"]["models"] = [{"name": "other:20b", "context_length": 131072}]
    result = check("--host", server.url)
    assert result.returncode == 1 and "131,072" not in result.stdout and "Ready" not in result.stdout
    server.answers["/api/ps"]["models"] = []
    assert "Ready" not in check("--host", server.url).stdout


def test_a_model_that_gives_no_answer_is_not_ready(server):
    server.answers["/api/generate"] = {}
    result = check("--host", server.url)
    assert "Ready" not in result.stdout


def test_cloud_off_needs_the_running_servers_own_word(server, tmp_path):
    home = tmp_path / "home"
    (home / ".ollama").mkdir(parents=True)
    (home / ".ollama" / "server.json").write_text('{"disable_ollama_cloud": true}', encoding="utf-8")
    del server.answers["/api/status"]
    result = check("--host", server.url, env={"HOME": str(home), "USERPROFILE": str(home)})
    assert "OK    Ollama.s cloud features are off" not in result.stdout.replace("'", ".")
    assert "does not say whether" in result.stdout
    server.answers["/api/status"] = {"cloud": {"disabled": "false"}}
    assert "cloud features are not set to off" in check("--host", server.url).stdout


def test_odd_answers_from_the_server_do_not_crash(server):
    server.answers["/api/version"] = ["not", "a", "dict"]
    result = check("--host", server.url)
    assert result.returncode == 1 and "Traceback" not in result.stderr
    server.answers["/api/version"] = {"version": "1"}
    server.answers["/api/ps"]["models"][0]["context_length"] = "64000"
    result = check("--host", server.url)
    assert result.returncode == 1 and "Traceback" not in result.stderr and "Ready" not in result.stdout


def test_an_auth_token_for_a_cloud_service_is_flagged_but_ollamas_own_is_not(server):
    flagged = check("--host", server.url, env={"ANTHROPIC_AUTH_TOKEN": "secret-token-9"})
    assert "ANTHROPIC_AUTH_TOKEN" in flagged.stdout and "secret-token-9" not in flagged.stdout
    fine = check("--host", server.url, env={"ANTHROPIC_AUTH_TOKEN": "ollama", "ANTHROPIC_BASE_URL": server.url})
    assert "ANTHROPIC_AUTH_TOKEN" not in fine.stdout


def test_the_small_default_context_is_a_stop(server):
    server.answers["/api/ps"]["models"][0]["context_length"] = 4096
    result = check("--host", server.url)
    assert result.returncode == 1 and "only 4,096 tokens" in result.stdout
    assert "dropped without a warning" in result.stdout and "Not ready" in result.stdout


def test_a_middling_context_is_a_warning_not_a_pass_without_comment(server):
    server.answers["/api/ps"]["models"][0]["context_length"] = 32768
    result = check("--host", server.url)
    assert result.returncode == 0 and "CHECK The model holds 32,768" in result.stdout


def test_a_cloud_model_is_never_accepted_as_local(server):
    server.answers["/api/tags"]["models"] = [{"name": "big:cloud", "remote_host": "https://ollama.com"}]
    result = check("--host", server.url)
    assert result.returncode == 1 and "run on Ollama's servers" in result.stdout
    assert "No model is downloaded to this computer" in result.stdout
    server.answers["/api/tags"]["models"] = [dict(LOCAL), {"name": "big:cloud"}]
    named = check("--host", server.url, "--model", "big:cloud")
    assert named.returncode == 1 and "is not downloaded to this computer" in named.stdout
    assert not [1 for path, _ in server.seen if path == "/api/generate"]


def test_cloud_features_left_on_are_flagged(server):
    server.answers["/api/status"] = {"cloud": {"disabled": False}}
    result = check("--host", server.url)
    assert "cloud features are not set to off" in result.stdout and "step 3" in result.stdout


def test_a_model_that_cannot_call_tools_is_a_stop_and_no_vision_needs_ocr(server, tmp_path):
    server.answers["/api/show"] = {"capabilities": ["completion"], "details": {"parameter_size": "3.2B"}}
    result = check("--host", server.url, env={"PATH": str(tmp_path)})
    assert result.returncode == 1 and "cannot call tools" in result.stdout
    assert "small model" in result.stdout and "cannot look at pictures" in result.stdout
    assert "Without it, scanned pages and photos cannot be read" in result.stdout


def test_cloud_keys_are_named_but_their_values_are_never_printed(server):
    result = check("--host", server.url, env={"OPENAI_API_KEY": "sk-secret-value-123"})
    assert "OPENAI_API_KEY" in result.stdout and "sk-secret-value-123" not in result.stdout + result.stderr


def test_no_server_says_what_to_do(server):
    url = server.url
    server.shutdown()
    server.server_close()
    result = check("--host", url)
    assert result.returncode == 1 and "No model server answered" in result.stdout


def test_quick_does_not_load_the_model_and_does_not_say_ready(server):
    result = check("--host", server.url, "--quick")
    assert result.returncode == 0 and "Ready" not in result.stdout
    assert not [1 for path, _ in server.seen if path == "/api/generate"]


def test_two_models_asks_which_one(server):
    server.answers["/api/tags"]["models"] = [dict(LOCAL), {"name": "other:20b"}]
    result = check("--host", server.url)
    assert "More than one model" in result.stdout and "Ready." not in result.stdout
