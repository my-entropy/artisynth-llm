# ArtiSynth LLM Model Modifier

Use natural language to modify ArtiSynth biomechanical models. Describe the
change you want, and the tool asks Google's Gemini API to produce the matching
Java code using ArtiSynth's own APIs.

## What it does

- **Suggests code** for a change (add a body, add damping, change a material, ...).
- **Applies the change directly** (`--apply`): it edits your `.java` file,
  compiles it against ArtiSynth, and feeds any compiler errors back to the AI
  until the model compiles (or restores the original file).
- **Interactive follow-ups**: ask refining questions after a suggestion.
- **A GUI** (`artisynth_llm_gui.py`) for people who prefer a window over the
  command line.

## Install

1. Install the one dependency:

   ```bash
   pip install google-genai
   ```

2. Get a free API key at <https://aistudio.google.com/apikey> and set it:

   **Windows (PowerShell):**
   ```powershell
   $env:GOOGLE_API_KEY = "your-api-key-here"
   ```

   **Windows (Command Prompt):**
   ```cmd
   set GOOGLE_API_KEY=your-api-key-here
   ```

   **Linux/macOS:**
   ```bash
   export GOOGLE_API_KEY="your-api-key-here"
   ```

   Alternatively, copy `.env.example` to `.env` and put your key in it.

3. Check everything works:

   ```bash
   python quickstart.py
   ```

   (On Windows you can also run `quickstart.bat`, which installs the dependency
   for you first.)

## Command-line usage

```bash
# Get a suggestion
python artisynth_llm_modifier.py model.java "Add damping to all rigid bodies"

# Have the AI edit the file, compile it, and fix any errors (saves a .bak)
python artisynth_llm_modifier.py model.java "Add a second rigid body" --apply

# Ask follow-up questions after the suggestion
python artisynth_llm_modifier.py model.java "Add an FEM model" --interactive

# Save the response as JSON
python artisynth_llm_modifier.py model.java "Modify constraints" --output result.json

# Diagnose your API connection / list models available to your key
python artisynth_llm_modifier.py --test-connection
```

### Command-line options

| Option | Description |
|--------|-------------|
| `--api-key KEY` | Use this API key (defaults to `GOOGLE_API_KEY`) |
| `--model NAME` | Use a specific Gemini model (default `gemini-3.6-flash`) |
| `--output FILE` | Save the response as JSON |
| `--interactive` | Enter interactive follow-up mode |
| `--apply` | Edit + compile + fix loop (writes a `.bak` backup) |
| `--test-connection` | Check the API connection and list available models |

## Python API

```python
from artisynth_llm_modifier import ArtiSynthLLMModifier

modifier = ArtiSynthLLMModifier()

result = modifier.modify_model("path/to/MyModel.java", "Add a muscle model")
print(result["analysis"])
print(result["code_changes"])
print(result["explanation"])

followup = modifier.ask_followup("How do I set the muscle activation?")
print(followup)
```

To apply changes programmatically (edit + compile + fix):

```python
result = modifier.apply_modification("path/to/MyModel.java", "Add damping")
print(result["status"])   # "ok" if it applied and compiled
print(result["diff"])     # unified diff of what changed
```

## Graphical interface

Run the GUI with:

```bash
python artisynth_llm_gui.py
```

On Windows you can also double-click `bin\artisynth_llm_gui.bat`; on macOS/Linux
run `bin/artisynth_llm_gui`. On first launch it asks for your Gemini API key and
saves it to a local (git-ignored) `.env` file, so you aren't re-prompted next time.

Workflow:

1. **Select Model File** (or **Paste Code**) — choose a `.java` model file, or
   paste the model source directly.
2. **Describe the Modification** — write the change you want in plain language.
3. Click **Get Suggestion** — the AI returns an analysis, the suggested code
   changes, and an explanation (shown in the "Details" and "Code Changes" tabs).

Buttons:

- **Get Suggestion** — ask the AI for changes without touching your file.
- **Apply & Compile** — have the AI edit a real file on disk, compile it, and
  fix any errors (a `.bak` backup is written). The resulting diff is shown in
  the "Details" tab.
- **Ask Follow-up** — ask a follow-up question about the current suggestion.
- **Save Result** — export the last suggestion to a `.json` file.
- **Clear** — reset all inputs and results.
- **Settings** — view/change the API key and the model name, and test the
  connection. The model defaults to the free Gemini model; enter a different
  model name to override it.

## Using it from a Java model

`src/artisynth/core/util/ArtiSynthLLMUtil.java` is a small wrapper you can call
from Java:

```java
String result = ArtiSynthLLMUtil.getModificationSuggestion(modelCode, request);
ArtiSynthLLMUtil.launchGUI();
```

## Project files

```
artisynth_core/
├── artisynth_llm_modifier.py   # Core tool: CLI + Python library
├── artisynth_llm_gui.py        # Optional GUI
├── artisynth_build.py          # Compiles a model .java against ArtiSynth
├── quickstart.py / .bat        # Setup + connection check
├── src/artisynth/core/util/ArtiSynthLLMUtil.java
├── .env.example                # Environment-variable template
└── README_ARTISYNTH_LLM.md     # This file
```

## Tips for good results

- **Provide the full model** (or the relevant sections) so the AI has context.
- **Be specific** about what you want to change.
- **Paste compiler errors** into your request if you already have them.
- **Use follow-ups** to refine a suggestion.
- **Review before applying** — always check AI-generated code.

## Safety notes

- **Use an existing model as your base.** The tool is meant to modify a
  known-good model file, not to author brand-new models from scratch.
  AI-generated code can reference ArtiSynth APIs incorrectly, and a model that
  compiles can still fail at runtime — always review and test the result.
- **`--apply` writes compiled output into ArtiSynth's shared `classes/`
  directory.** Avoid generating a class whose name collides with an existing
  ArtiSynth class, as this could overwrite a compiled `.class` file and break
  ArtiSynth. Stick to modifying an existing model in its own package.
- **A `.bak` backup is written** and the original file is restored if the
  result won't compile — but keep your own backup (or commit) first.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `GOOGLE_API_KEY not provided` | Set `GOOGLE_API_KEY` or pass `--api-key`. |
| `google-genai not installed` | `pip install google-genai`. |
| Connection failed | `python artisynth_llm_modifier.py --test-connection` shows the exact cause. |
| Rate limit exceeded | Wait a moment; free tier is ~60 requests/min. |

## API key security

- Never commit a real API key.
- Use the `GOOGLE_API_KEY` environment variable, or a git-ignored `.env` file.
- Rotate the key if it is ever exposed.

## Credits

Created by [my-entropy](https://github.com/my-entropy).

## License

Released under the same 2-clause BSD license as ArtiSynth. See the `LICENSE`
file in the distribution directory for details. Always review LLM-generated
code before using it in production.
