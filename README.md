# PROJECT AWAKENING

**An open research project exploring machine-like cognitive architectures and operational indicators associated with consciousness.**

> Scientific boundary: this project does not claim to create, detect, or prove subjective experience. It builds inspectable cognitive mechanisms and experiments that can test specific hypotheses.

## Aims
- Build a small, modular cognitive architecture from first principles.
- Make internal state, memory, attention, prediction, and self-monitoring inspectable.
- Run reproducible experiments on continuity, integration, adaptation, and metacognitive calibration.
- Keep the baseline usable on low-resource CPUs; neural models are optional adapters, not requirements.

## Architecture (initial prototype)
Perception events enter a bounded **Global Workspace**. A lightweight **World Model** maintains predictions, **Memory** stores episodic records, **Self Model** tracks system state, and **Metacognition** estimates confidence. A **Motivation Engine** ranks candidate goals and an **Action Engine** records selected actions.

## Quick start
Requires Python 3.10+; no third-party packages for the core prototype.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m awakening
```

Run tests: `python -m pytest`

## Windows executable

A Windows `.exe` is built automatically by GitHub Actions. Open the repository's **Actions** tab, select **Build Windows EXE**, then download the `PROJECT-AWAKENING-Windows` artifact from a successful run. Extract the ZIP and run `PROJECT-AWAKENING.exe`. Python does not need to be installed on the target PC.

The application stores its local SQLite data under `%APPDATA%\\PROJECT-AWAKENING`.

## Desktop GUI

Launch the native desktop app (Tkinter, no extra dependencies):

```bash
python -m awakening.gui
# or, after installation:
awakening-gui
```

The GUI includes an overview dashboard, observation publisher, cognitive-cycle runner, episodic-memory browser, and operational self-model viewer. The **Advanced Lab** adds an optional local Ollama chat, image metadata inspection and optional local vision-model analysis, a small online classifier, optional text-to-speech, and a permission-gated local agent. It uses the same SQLite memory store as the core. On Windows, use a standard Python installer that includes Tcl/Tk.

## Persistent memory
By default, episodic records are stored in `.awakening/episodes.sqlite3` (SQLite, standard library). Set `AWAKENING_HOME` to choose another data directory. For isolated tests or temporary sessions, pass `memory_path=":memory:"` to `AwakeningCore`. The memory API supports `remember()`, `recent()`, filtering by event kind, and bounded retention.

## Research phases
1. **F0 — Foundations:** definitions, hypotheses, ethics, and experimental protocol.
2. **F1 — Cognitive core:** event stream, workspace, scheduler, and state snapshots.
3. **F2 — Memory:** working, episodic, and semantic memory with persistence.
4. **F3 — Self model:** system identity, capabilities, limits, and state.
5. **F4 — Metacognition:** confidence, uncertainty, and error monitoring.
6. **F5 — Perception/world model:** inputs and prediction-error tracking.
7. **F6 — Integration:** goal selection and action interface.
8. **F7 — Evaluation:** ablations, reproducible benchmarks, and independent review.

## Safety principles
- Never represent fluent self-reports as evidence of sentience.
- No autonomous access to money, accounts, devices, or external services.
- All external actions must be explicitly permissioned and logged.
- Provide a hard stop and inspectable state.
- Do not design experiments intended to cause suffering.

See [docs/RESEARCH_PLAN.md](docs/RESEARCH_PLAN.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), and [docs/ETHICS.md](docs/ETHICS.md).

## Optional advanced capabilities

- **Local conversation:** install [Ollama](https://ollama.com), start it locally, and download a small model (for example `ollama pull llama3.2:1b`). Open Advanced Lab → Local AI Chat. The app restricts this bridge to loopback addresses; it does not call a cloud API.
- **Image perception:** image metadata works without a model. For semantic image descriptions, install a compatible Ollama vision model (for example `ollama pull llava:7b`) and use Advanced Lab → Vision. Large vision models may exceed low-RAM computers.
- **Online learning:** train a tiny inspectable classifier using labeled numeric feature examples. Its weights are saved locally in `learning.json`. This is not general-purpose neural intelligence.
- **Voice output:** optional. Install `pip install pyttsx3` in a Python installation; the packaged EXE does not bundle a speech engine by default.
- **Safe agent:** can propose only local memory and cognitive-cycle operations. Each action requires manual approval; arbitrary shell commands, account access, and external actions are not supported.

These are modular capabilities, not evidence of consciousness. Speech recognition, autonomous self-modification, unrestricted agents, and a trained general-purpose neural model are not included.
