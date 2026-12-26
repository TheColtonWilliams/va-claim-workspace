#!/usr/bin/env python3
"""Check that an AI model on this computer is ready for this workspace.

    check_local.py                  list the models on this computer and check the setup
    check_local.py --model NAME     also load that model and check what it can do
    check_local.py --quick          skip loading the model (no speed or context check)

It talks only to the model server on this computer (Ollama, at 127.0.0.1:11434 unless you
give --host). It refuses any other address, and it sends the model nothing but a few words of
its own. It never reads your records.

What it cannot check: what your AI tool reports to its maker, your web browser, and Google
Drive. A pass here covers the model, not those.
"""

from __future__ import annotations

import argparse
import http.client
import ipaddress
import json
import os
import socket
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_HOST = "http://127.0.0.1:11434"
NEEDED_CONTEXT = 32000          # below this the rules and one skill do not fit beside a record
GOOD_CONTEXT = 64000            # what the agent tools and Ollama's own docs ask for
SMALL_MODEL = 20.0              # billions of parameters. A 9-billion model failed the interview test.
CLOUD_VARIABLES = ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY",
                   "OPENROUTER_API_KEY", "MISTRAL_API_KEY", "XAI_API_KEY", "GROQ_API_KEY",
                   "AZURE_OPENAI_API_KEY", "OLLAMA_API_KEY")
BASE_URL_VARIABLES = ("ANTHROPIC_BASE_URL", "OPENAI_BASE_URL", "OPENAI_API_BASE", "OLLAMA_HOST")
# What the model is given to time its reading: plain filler of this script's own, never a record.
FILLER = " ".join(f"This is line {n} of a plain test passage with nothing in it." for n in range(1, 61))
QUESTION = "Answer with the one word: ready"
SYNC_FOLDERS = ("onedrive", "icloud", "mobile documents", "dropbox", "google drive", "googledrive")


class Report:
    def __init__(self):
        self.failed = self.warned = 0

    def ok(self, text):
        print(f"  OK    {text}")

    def warn(self, text):
        self.warned += 1
        print(f"  CHECK {text}")

    def fail(self, text):
        self.failed += 1
        print(f"  STOP  {text}")

    def note(self, text):
        print(f"        {text}")


def local_base(address: str) -> str | None:
    """The address as a URL that names this computer by number, or None if it is anywhere else.

    The name is looked up once, here. Every later request goes to the number that was checked, so a
    name cannot point somewhere else between the check and the request.
    """
    text = address.strip()
    if "//" not in text:
        if text.count(":") > 1 and not text.startswith("["):        # a bare IPv6 address such as ::1
            text = f"[{text}]"
        elif text.startswith(":"):                  # ":11434" is how OLLAMA_HOST gives a port alone
            text = "127.0.0.1" + text
        text = "http://" + text
    try:
        parsed = urlparse(text)
        host, port = (parsed.hostname or ""), parsed.port
    except ValueError:
        return None
    if not host or parsed.scheme not in ("http", "https"):
        return None
    if host in ("0.0.0.0", "::"):                   # "listen on every address": reach it on this computer
        host = "127.0.0.1"
    try:
        found = [info[4][0].split("%")[0] for info in socket.getaddrinfo(host, None)]
        if not found or not all(ipaddress.ip_address(item).is_loopback for item in found):
            return None
    except (OSError, ValueError):
        return None
    number = found[0]
    return f"{parsed.scheme}://{f'[{number}]' if ':' in number else number}:{port or 11434}"


def listens_to_network(address: str) -> bool:
    text = address.strip().split("//")[-1]
    return text.startswith(("0.0.0.0", "[::]"))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise urllib.error.URLError("the server tried to send this check to another address")


def call(base: str, path: str, body: dict | None = None, timeout: float = 15):
    """One request to the server on this computer. Returns the JSON, or raises OSError."""
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(base + path, data=data, headers={"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())  # no proxy, no redirect
    try:
        with opener.open(request, timeout=timeout) as response:
            answer = json.loads(response.read().decode("utf-8", "replace") or "{}")
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:200]
        raise OSError(f"the server answered {error.code}: {detail}") from None
    except (urllib.error.URLError, http.client.HTTPException, TimeoutError, ValueError) as error:
        raise OSError(str(getattr(error, "reason", error)) or type(error).__name__) from None
    if not isinstance(answer, dict):
        raise OSError("the server's answer was not in the form Ollama uses")
    return answer


def is_cloud(model: dict) -> bool:
    name = (model.get("name") or model.get("model") or "").lower()
    return name.endswith(":cloud") or name.endswith("-cloud") or bool(model.get("remote_host")) \
        or bool(model.get("remote_model"))


def billions(text: str) -> float | None:
    """'8.9B' -> 8.9, '770M' -> 0.77. None when the server gave no size."""
    text = (text or "").strip().upper()
    try:
        if text.endswith("B"):
            return float(text[:-1])
        if text.endswith("M"):
            return float(text[:-1]) / 1000
    except ValueError:
        pass
    return None


def tokens(path: Path) -> int:
    try:
        return len(path.read_text(encoding="utf-8")) // 4
    except OSError:
        return 0


def check_environment(report: Report) -> None:
    print("\nThis computer")
    set_keys = [name for name in CLOUD_VARIABLES if os.environ.get(name)]
    base_url = os.environ.get("ANTHROPIC_BASE_URL")
    if os.environ.get("ANTHROPIC_AUTH_TOKEN") and not (base_url and local_base(base_url)):
        set_keys.append("ANTHROPIC_AUTH_TOKEN")        # with a local address beside it, it is Ollama's own
    if set_keys:
        report.warn(f"These are set in this window and belong to cloud AI services: {', '.join(set_keys)}. "
                    f"A tool that finds one may use that service. Start your AI tool from a window where "
                    f"they are not set.")
    else:
        report.ok("No cloud AI key that this check knows of is set in this window.")
    for name in BASE_URL_VARIABLES:
        value = os.environ.get(name)
        if value and local_base(value) is None:
            report.fail(f"{name} points to another computer. A model there is not on this computer.")
    lowered = str(ROOT).lower()
    hits = [name for name in SYNC_FOLDERS if name in lowered]
    if hits:
        report.warn("This project folder is inside a folder that copies itself to the internet "
                    f"({hits[0]}). Move the project somewhere that does not sync.")
    else:
        report.ok("The project folder is not inside a folder that syncs by itself (by its path).")
    profile = ROOT / "claim-workspace" / "CASE_PROFILE.md"
    try:
        storage = next((line for line in profile.read_text(encoding="utf-8").splitlines()
                        if "**Storage:**" in line), "")
    except OSError:
        storage = ""
    if "google drive" in storage.lower() and "local only" not in storage.lower():
        report.warn("Your case profile says Google Drive. Google holds a copy of your files. A model on "
                    "this computer does not change that.")


def check_ocr(report: Report, vision: bool | None) -> None:
    print("\nReading scans and photos")
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        import ocr
        problems = ocr.missing()
    except ImportError:
        problems = ["scripts/ocr.py is missing from this project."]
    if not problems:
        report.ok("OCR is set up on this computer. It reads typed pages well and handwriting poorly.")
    elif vision:
        for line in problems:
            report.warn(f"{line} Your model can look at pictures, so this is optional, but OCR is steadier "
                        f"on dates.")
    else:
        for line in problems:
            report.fail(f"{line} Without it, scanned pages and photos cannot be read.")


def check_budget(report: Report, context: int | None) -> None:
    rules = tokens(ROOT / "AGENTS.md")
    skills = sorted(((tokens(path), path.stem) for path in (ROOT / ".claude" / "commands").glob("*.md")),
                    reverse=True)
    if not rules or not skills or not context:
        return
    print("\nRoom for the instructions (rough count: 4 characters to a token)")
    report.note(f"The rules (AGENTS.md) take about {rules:,} tokens of the {context:,} the model has. "
                f"Your AI tool's own instructions take more.")
    for size, name in skills[:4]:
        left = context - rules - size
        report.note(f"{name}: about {size:,}. Left for your records and the answer: about {max(left, 0):,}.")
    if rules > 4000:
        report.warn("AGENTS.md has grown past about 4,000 tokens. On a local model, keep added rules short.")


def run(args) -> int:
    report = Report()
    print("Checking the AI model on this computer.")
    host = args.host or os.environ.get("OLLAMA_HOST") or DEFAULT_HOST
    base = local_base(host)
    print("\nThe model server")
    if base is None:
        where = "The address in OLLAMA_HOST" if not args.host else "The address you gave"
        report.fail(f"{where} is not this computer, or cannot be read. This check only talks to a server "
                    f"on this computer (127.0.0.1 or localhost).")
        print("\nNot ready. Nothing was sent anywhere.")
        return 1
    if listens_to_network(host):
        report.warn("OLLAMA_HOST is set to 0.0.0.0, so the model server answers other computers on your "
                    "network too. Unset it unless you mean that.")
    try:
        version = call(base, "/api/version").get("version", "?")
        models = call(base, "/api/tags").get("models") or []
    except OSError as error:
        report.fail(f"No model server answered at {base} ({error}). Start Ollama, then run this again.")
        check_environment(report)
        check_ocr(report, None)
        print("\nNot ready. See the README: \"Run the AI on your own computer\".")
        return 1
    report.ok(f"Ollama {version} answers at {base}, on this computer.")

    on_disk = [m for m in models if not is_cloud(m)]
    hosted = [m for m in models if is_cloud(m)]
    if hosted:
        report.warn("These names run on Ollama's servers, not on this computer. Never pick one: "
                    + ", ".join(m.get("name", "?") for m in hosted))
    try:                                             # only the running server's own word counts
        cloud = call(base, "/api/status").get("cloud")
        cloud_off = isinstance(cloud, dict) and cloud.get("disabled") is True
        asked_server = True
    except OSError:
        cloud_off = asked_server = False
    if cloud_off:
        report.ok("Ollama's cloud features are off (cloud models and its web search).")
    elif not asked_server:
        report.warn("This version of Ollama does not say whether its cloud features are off. Update Ollama, "
                    "turn them off as step 3 of \"Run the AI on your own computer\" in the README shows, "
                    "restart it and run this again.")
    else:
        report.warn("Ollama's cloud features are not set to off. Turn them off as step 3 of \"Run the AI on "
                    "your own computer\" in the README shows, then restart Ollama. Do not run `ollama signin`.")
    if not on_disk:
        report.fail("No model is downloaded to this computer yet. See the README for which to get.")
        check_environment(report)
        check_ocr(report, None)
        print("\nNot ready.")
        return 1

    print("\nThe model")
    names = [str(m.get("name") or m.get("model") or "?") for m in on_disk]
    asked = args.model or (names[0] if len(names) == 1 else None)
    chosen = vision = context = None
    if asked is None:
        report.warn("More than one model is on this computer: " + ", ".join(names)
                    + ". Run this again with --model and the one you will use.")
    elif asked in names:
        chosen = asked
    elif ":" not in asked and f"{asked}:latest" in names:      # Ollama reads a bare name as name:latest
        chosen = f"{asked}:latest"
    else:
        report.fail(f"'{asked}' is not downloaded to this computer. Give the whole name, as one of: "
                    f"{', '.join(names)}.")
    shown = {}
    if chosen:
        try:
            shown = call(base, "/api/show", {"model": chosen})
        except OSError as error:
            report.fail(f"The server could not describe '{chosen}' ({error}).")
            chosen = None
    if chosen and (shown.get("remote_host") or shown.get("remote_model")):
        report.fail(f"'{chosen}' runs on another computer, not this one.")
        chosen = None
    answered = False
    if chosen:
        abilities = shown.get("capabilities") or []
        details = shown.get("details") or {}
        size = billions(details.get("parameter_size", ""))
        report.ok(f"{chosen} is on this computer ({details.get('parameter_size') or 'size not given'}, "
                  f"{details.get('quantization_level') or 'build not given'}).")
        if abilities:
            vision = "vision" in abilities
            if "tools" in abilities:
                report.ok("It can call tools, which an agent tool needs to run the scripts.")
            else:
                report.fail("It cannot call tools, so an agent tool cannot run the scripts with it. Pick a "
                            "model that lists tools.")
            if vision:
                report.ok("It can look at pictures. Dates it reads from a picture still need your check.")
            else:
                report.note("It cannot look at pictures. Scans and photos are read by OCR instead.")
        else:
            report.warn("The server did not say what this model can do. Check that it lists tools.")
        if size is not None and size < SMALL_MODEL:
            report.warn(f"This is a small model ({details.get('parameter_size')}). Use it for sorting records "
                        f"only. When this project was tested with a model of 9 billion, "
                        f"it sorted records correctly, but on an interview it made up rating criteria and "
                        f"dropped the veteran's \"I think\" and \"maybe\". Do not use it for the four rounds "
                        f"or for drafting.")
        elif size is not None:
            report.note("This project has not been tested with a model this size. Check everything it drafts "
                        "against the transcript yourself.")
        if not args.quick:
            print("\nLoading the model (this can take a minute)")
            # A number that changes each run, so the server times a real read and not a remembered one.
            opening = f"Test run {int.from_bytes(os.urandom(4), 'big')}. "
            try:
                answer = call(base, "/api/generate", {"model": chosen, "prompt": opening + FILLER + "\n\n" + QUESTION,
                                                      "stream": False, "think": False,
                                                      "options": {"num_predict": 24}}, timeout=900)
                running = call(base, "/api/ps").get("models") or []
            except OSError as error:
                report.fail(f"The model did not answer ({error}).")
                answer, running = {}, []
            answered = bool(answer.get("response") or answer.get("thinking") or answer.get("eval_count"))
            if answer and not answered:
                report.fail("The model loaded but gave no answer.")
            mine = next((m for m in running if isinstance(m, dict)
                         and chosen in (m.get("name"), m.get("model"))), None)
            context = (mine or {}).get("context_length")
            if not isinstance(context, int) or isinstance(context, bool):
                context = None
            if context is None:
                report.fail("The server did not say how much this model can hold at once, so this check "
                            "cannot tell whether the rules fit. Update Ollama, then run `ollama ps` and read "
                            "the CONTEXT column: it should be 64000 or more.")
            elif context < NEEDED_CONTEXT:
                report.fail(f"The model is set to hold only {context:,} tokens at once. The rules alone will "
                            f"not fit, and what does not fit is dropped without a warning. Set the context "
                            f"length to 64000 (README) and restart Ollama.")
            elif context < GOOD_CONTEXT:
                report.warn(f"The model holds {context:,} tokens at once. That works for sorting and short "
                            f"tasks. Agent tools ask for 64000.")
            else:
                report.ok(f"The model holds {context:,} tokens at once.")
            if mine and isinstance(mine.get("size"), (int, float)) and mine["size"] > 0 \
                    and isinstance(mine.get("size_vram"), (int, float)):
                share = mine["size_vram"] / mine["size"]
                if share < 0.05:
                    report.warn("The model is running on the processor alone, with no graphics card. Expect "
                                "it to be slow: minutes for each step.")
                elif share < 0.95:
                    report.warn("Only part of the model fits on the graphics card, so it will be slower.")
            count, spent = answer.get("eval_count"), answer.get("eval_duration")
            read, read_time = answer.get("prompt_eval_count"), answer.get("prompt_eval_duration")
            numbers = all(isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0
                          for v in (count, spent))
            if not all(v is None or isinstance(v, (int, float)) for v in (read, read_time)):
                read = read_time = None
            if numbers:
                speed = count / (spent / 1e9)
                line = f"It writes about {speed:.0f} tokens a second (a token is about three quarters of a word)"
                if read and read_time and read >= 200:
                    reading = read / (read_time / 1e9)
                    minutes = 12000 / reading / 60
                    line += (f" and reads about {reading:.0f} a second, so a first read of the rules and one "
                             f"skill takes about {minutes:.0f} minute(s)" if minutes >= 1 else
                             f" and reads about {reading:.0f} a second")
                (report.warn if speed < 10 else report.ok)(line + ".")
    check_budget(report, context)
    check_ocr(report, vision)
    check_environment(report)

    print()
    if report.failed:
        print(f"Not ready: {report.failed} thing(s) marked STOP above.")
        return 1
    if chosen and answered and not args.quick:
        print("Ready." if not report.warned else f"Ready, with {report.warned} thing(s) marked CHECK above.")
        print(f"{chosen} runs on this computer. This check covers that model only. It cannot see which model "
              f"your AI tool is set to use: confirm the tool names this one. It does not cover what the tool "
              f"reports to its maker, your web browser, or Google Drive.")
        print("If your tool uses this model, write this on the AI model line of claim-workspace/CASE_PROFILE.md:")
        print(f"  on this computer ({chosen} through Ollama, checked {date.today().isoformat()})")
        return 0
    print("The server is on this computer. Run this again with --model NAME, and without --quick, to check "
          "the model itself.")
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Check that an AI model on this computer is ready.")
    parser.add_argument("--model", help="the model you will use, as `ollama ls` names it")
    parser.add_argument("--host", help=f"the server on this computer (default {DEFAULT_HOST})")
    parser.add_argument("--quick", action="store_true", help="do not load the model")
    return run(parser.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
