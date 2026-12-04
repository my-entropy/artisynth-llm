#!/usr/bin/env python3
# Copyright (c) 2026, by the Authors: my-entropy
#
# This software is freely available under a 2-clause BSD license. Please see
# the LICENSE file in the ArtiSynth distribution directory for details.
"""
ArtiSynth LLM Model Modifier
This tool uses Google's Gemini free API to help modify ArtiSynth models.
Users can describe changes they want to make, and the LLM will suggest modifications
using ArtiSynth-specific APIs and methods.
"""

import os
import sys
import json
import shutil
import difflib
import argparse
import re
from pathlib import Path
from typing import Optional, Dict, List

try:
    from google import genai
    from google.genai import types
except ImportError:
    print("Error: google-genai not installed. Install with:")
    print("  pip install google-genai")
    sys.exit(1)

from artisynth_build import compile_java

# Markers used by the AI to describe edits to a model file. The AI outputs one
# or more blocks of this form; each is applied as an exact-string replacement:
#   @@@REPLACE@@@
#   <<<OLD>>>
#   <existing code, verbatim>
#   <<<NEW>>>
#   <replacement code>
#   @@@END@@@
REPLACE_START = "@@@REPLACE@@@"
OLD_TAG = "<<<OLD>>>"
NEW_TAG = "<<<NEW>>>"
END_TAG = "@@@END@@@"

ROOT = Path(__file__).resolve().parent
ENV_FILE = ROOT / ".env"

# Default model: the free Gemini Flash model. Override with the
# ARTISYNTH_LLM_MODEL environment variable, a --model flag, or the GUI.
DEFAULT_MODEL = "gemini-3.6-flash"


def load_env():
    """Load GOOGLE_API_KEY / GEMINI_API_KEY from a local .env file (if present).

    Parses KEY=VALUE lines. Values already present in the environment take
    precedence, so a real environment variable always wins over .env.
    """
    if not ENV_FILE.is_file():
        return
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and value and key not in os.environ:
            os.environ[key] = value


def save_env_var(key, value):
    """Persist a KEY=VALUE pair to the local .env file (git-ignored).

    Updates the existing line in place, or appends it if missing, and also
    sets the value in the current process so it takes effect immediately.
    """
    lines = []
    if ENV_FILE.is_file():
        lines = ENV_FILE.read_text(encoding="utf-8").splitlines()
    out = []
    updated = False
    for line in lines:
        if line.lstrip().startswith(key + "="):
            out.append("%s=%s" % (key, value))
            updated = True
        else:
            out.append(line)
    if not updated:
        out.append("%s=%s" % (key, value))
    ENV_FILE.write_text("\n".join(out).rstrip("\n") + "\n", encoding="utf-8")
    os.environ[key] = value


def save_api_key(api_key):
    """Persist an API key to the local .env file (used by the GUI).

    Updates the GOOGLE_API_KEY line in place, or appends it if missing, and
    also sets the key in the current process so it takes effect immediately.
    The .env file is git-ignored, so the key is not committed.
    """
    save_env_var("GOOGLE_API_KEY", api_key)
    os.environ["GEMINI_API_KEY"] = api_key


# Populate os.environ from .env as soon as this module is imported.
load_env()


class ArtiSynthLLMModifier:
    """Main class for ArtiSynth model modification using Gemini API."""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """Initialize the modifier with API key and model."""
        load_env()
        if api_key is None:
            api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GOOGLE_API_KEY not provided. Set the GOOGLE_API_KEY (or "
                "GEMINI_API_KEY) environment variable or pass it as an argument."
            )

        self.client = genai.Client(api_key=api_key)
        self.model_name = model or os.getenv("ARTISYNTH_LLM_MODEL", DEFAULT_MODEL)
        self.conversation_history = []

    def _generate(self, contents, max_output_tokens: int = 2048, temperature: float = 0.7):
        """Single entry point for all Gemini API calls (google.genai SDK)."""
        return self.client.models.generate_content(
            model=self.model_name,
            contents=contents,
            config=types.GenerateContentConfig(
                max_output_tokens=max_output_tokens,
                temperature=temperature,
            ),
        )

    def _get_artisynth_context(self) -> str:
        """Return ArtiSynth API context for the LLM."""
        return """
# ArtiSynth Model API Reference

## Key Classes and Methods:

### RootModel
- Base class for all ArtiSynth models
- Main methods:
  - `build()`: Initialize model components
  - `addRootModel()`: Add components to the model
  - `setMaxStepSize()`: Set simulation step size
  - `addTimestep()`: Add model to simulation

### RigidBody
- Represents rigid bodies in simulation
- Methods:
  - `setMass()`: Set mass
  - `setInertia()`: Set inertia
  - `setDynamic()`: Set dynamic/static state
  - `setPosition()`, `setOrientation()`: Set pose
  - `addShape()`: Add collision shape

### FemModel3d
- Finite element model for deformable bodies
- Methods:
  - `addNode()`: Add FEM node
  - `addElement()`: Add FEM element
  - `setMaterial()`: Set material properties
  - `setDensity()`: Set density

### Particle & ParticleAttachment
- Particle-based components
- Methods:
  - `setPosition()`: Set location
  - `setMass()`: Set mass
  - `setDynamic()`: Toggle dynamics

### Material Classes
- LinearMaterial, NeoHookean, MooneyRivlin
- Methods:
  - `setYoungsModulus()`: Set stiffness
  - `setPoissonsRatio()`: Set Poisson's ratio
  - `setDensity()`: Set material density

### Constraints & Contact
- RigidTransformConstraint, PlanarConnector, AxialSpring
- Methods:
  - `setCompliance()`: Set constraint compliance
  - `setDamping()`: Set damping
  - `setRange()`: Set motion range

### Common Vector Types
- Point3d, Vector3d, AxisAngle, Quaternion
- Used for positions, velocities, and orientations

## Typical Model Structure:
```java
public class MyModel extends RootModel {
    public void build(String[] args) throws IOException {
        // Set simulation parameters
        setMaxStepSize(0.01);
        
        // Add rigid bodies
        RigidBody body = new RigidBody("body_name");
        body.setMass(1.0);
        body.setPosition(new Point3d(x, y, z));
        addRigidBody(body);
        
        // Add FEM models
        FemModel3d fem = new FemModel3d("fem_name");
        // ... build FEM structure
        addModel(fem);
        
        // Add constraints/connections
        // ... add constraints
    }
}
```

## Common Patterns:
- Use `addRigidBody()`, `addModel()`, `addMesh()` to add components
- Use `attachPoint()` to attach particles to bodies
- Use `new AxisAngle()` for rotations, `new Point3d(x,y,z)` for positions
- FEM nodes are added with `addNode()`, elements with `addElement()`
- Materials are typically set before adding to model
"""

    def modify_model(self, model_file: str, modification_request: str) -> Dict:
        """
        Request modifications to an ArtiSynth model.
        
        Args:
            model_file: Path to the Java model file or model code snippet
            modification_request: User's description of desired changes
            
        Returns:
            Dictionary with 'suggestion', 'code_changes', and 'explanation'
        """
        
        # Read model file if it's a path
        if os.path.isfile(model_file):
            with open(model_file, 'r') as f:
                model_code = f.read()
            model_display = f"File: {model_file}"
        else:
            # Assume it's code directly
            model_code = model_file
            model_display = "Provided code"
        
        # Build the prompt
        system_context = self._get_artisynth_context()
        
        prompt = f"""You are an expert in ArtiSynth model development. 
        
{system_context}

The user wants to modify their ArtiSynth model with this request:
"{modification_request}"

Current Model ({model_display}):
```java
{model_code}
```

Please provide:
1. A brief analysis of what needs to change
2. The specific code modifications needed
3. An explanation of the ArtiSynth methods/concepts being used

Format your response as:
ANALYSIS: [your analysis]
CODE_CHANGES:
[code to add or modify]
EXPLANATION: [explanation]
"""
        
        # Add to conversation history for context
        self.conversation_history.append({
            "role": "user",
            "content": prompt
        })
        
        # Call Gemini API
        try:
            response = self._generate(prompt)
            
            response_text = response.text
            
            # Parse response
            result = {
                "raw_response": response_text,
                "status": "success"
            }
            
            # Try to extract sections
            if "ANALYSIS:" in response_text:
                result["analysis"] = response_text.split("CODE_CHANGES:")[0].replace("ANALYSIS:", "").strip()
            
            if "CODE_CHANGES:" in response_text:
                parts = response_text.split("CODE_CHANGES:")
                code_section = parts[1].split("EXPLANATION:")[0] if "EXPLANATION:" in parts[1] else parts[1]
                result["code_changes"] = code_section.strip()
            
            if "EXPLANATION:" in response_text:
                result["explanation"] = response_text.split("EXPLANATION:")[-1].strip()
            
            # Add to history for follow-up questions
            self.conversation_history.append({
                "role": "assistant",
                "content": response_text
            })
            
            return result
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "message": f"Gemini API error: {e}",
            }
    
    def ask_followup(self, question: str) -> str:
        """Ask a follow-up question about the previous modification."""
        if not self.conversation_history:
            return "No previous conversation. Please use modify_model() first."
        
        self.conversation_history.append({
            "role": "user",
            "content": question
        })
        
        try:
            # Build conversation contents with SDK role names ('model', not 'assistant')
            contents = [
                types.Content(
                    role="user" if msg["role"] == "user" else "model",
                    parts=[types.Part(text=msg["content"])],
                )
                for msg in self.conversation_history
            ]
            response = self._generate(contents, max_output_tokens=1024)
            
            response_text = response.text
            self.conversation_history.append({
                "role": "assistant",
                "content": response_text
            })
            
            return response_text
            
        except Exception as e:
            return f"Error: {str(e)}"

    # Applying changes directly: edit -> compile -> fix -> iterate

    @staticmethod
    def parse_edits(text: str) -> List[tuple]:
        """Parse REPLACE blocks from an LLM response into (old, new) pairs."""
        edits = []
        for part in text.split(REPLACE_START)[1:]:
            if OLD_TAG not in part or NEW_TAG not in part:
                continue
            rest = part.split(OLD_TAG, 1)[1]
            old, rest = rest.split(NEW_TAG, 1)
            new = rest.split(END_TAG, 1)[0]
            old = old.strip("\n")
            new = new.strip("\n")
            if old:
                edits.append((old, new))
        return edits

    @staticmethod
    def extract_full_file(text: str) -> Optional[str]:
        """If the LLM returned the whole file in a java fence, return it."""
        for m in re.finditer(r"```(?:java)?\s*\n?(.*?)\n?```", text, re.DOTALL):
            code = m.group(1)
            if "class" in code and ("RootModel" in code or "build(" in code):
                return code.strip("\n")
        return None

    @staticmethod
    def apply_edits(code: str, edits: List[tuple]) -> tuple:
        """Apply (old, new) replacements. Returns (new_code, failures, applied)."""
        result = code
        failures = []
        applied = []
        for i, (old, new) in enumerate(edits):
            if not old.strip():
                if new.strip():
                    failures.append(
                        "edit %d: empty OLD block (if you meant to replace the "
                        "whole file, put the full file inside a ```java fence)" % (i + 1)
                    )
                continue
            idx = result.find(old)
            if idx == -1:
                norm_old = "\n".join(line.rstrip() for line in old.split("\n"))
                if norm_old != old:
                    idx = result.find(norm_old)
                    if idx != -1:
                        old = norm_old
            if idx == -1:
                failures.append(
                    "edit %d: OLD block not found in the current file" % (i + 1)
                )
                continue
            count = result.count(old)
            if count > 1:
                failures.append(
                    "edit %d: OLD block matches %d locations - include more "
                    "surrounding code to make it unique" % (i + 1, count)
                )
                continue
            result = result[:idx] + new + result[idx + len(old):]
            applied.append((old, new))
        return result, failures, applied

    @staticmethod
    def _make_diff(orig: str, new: str) -> str:
        """Return a unified diff between two versions of a model file."""
        diff = difflib.unified_diff(
            orig.splitlines(), new.splitlines(),
            lineterm="", fromfile="original", tofile="modified",
        )
        return "\n".join(diff)

    @staticmethod
    def _write_model(path: Path, text: str, newline: str):
        """Write model text back, preserving the file's original line endings."""
        path.write_bytes(text.replace("\n", newline).encode("utf-8"))

    def _build_edit_prompt(self, current: str, request: str, feedback: List[str]) -> str:
        parts = [
            """You are an expert ArtiSynth model editor. Implement this change to the model:

"%s"

Current model file content:

```java
%s
```

Output your edits as one or more REPLACE blocks, each in EXACTLY this format:

@@@REPLACE@@@
<<<OLD>>>
<exact code from the file, copied verbatim, preserving indentation>
<<<NEW>>>
<replacement code>
@@@END@@@

Rules:
- OLD must be a contiguous block that appears EXACTLY once in the current file.
- Output ONLY the REPLACE blocks. No markdown fences around them, no commentary.
- You may output several blocks to make multiple changes.""" % (request, current)
        ]
        if feedback:
            parts.append(
                "\n\nFeedback from the previous attempt (fix these issues):\n"
                + "\n".join(feedback)
            )
        parts.append("\nNow output the REPLACE blocks:")
        return "\n".join(parts)

    def apply_modification(
        self,
        model_file: str,
        modification_request: str,
        max_iterations: int = 4,
        on_status: Optional[callable] = None,
    ) -> Dict:
        """Have the AI implement changes directly.

        The AI edits the file, the result is compiled, and any compiler errors
        are fed back to the AI until the model compiles (or we give up and
        restore the original file). A backup is saved as <file>.bak.

        Returns a dict with keys: status, iterations, applied, diff, compile,
        backup, model_file (plus 'error' on failure).
        """
        #WORK IN PROGRESS: This method is still under development and may not work as expected.
        if not os.path.isfile(model_file):
            return {"status": "error", "error": "model file not found: %s" % model_file}

        path = Path(model_file)
        raw = path.read_bytes()
        newline = "\r\n" if b"\r\n" in raw else "\n"
        orig = raw.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")

        backup = str(path) + ".bak"
        shutil.copy2(model_file, backup)

        current = orig
        feedback = []
        last_compile = ""
        last_diff = ""

        for it in range(1, max_iterations + 1):
            if on_status:
                on_status("Iteration %d/%d: asking AI to edit the model..." % (it, max_iterations))

            prompt = self._build_edit_prompt(current, modification_request, feedback)
            try:
                response = self._generate(prompt, max_output_tokens=8192, temperature=0.3)
                text = response.text
            except Exception as e:
                self._write_model(path, current, newline)
                return {
                    "status": "error",
                    "error": "Gemini API call failed: %s" % e,
                    "diff": last_diff,
                    "compile": last_compile,
                    "backup": backup,
                    "model_file": model_file,
                }

            edits = self.parse_edits(text)
            failures = None
            applied = []
            new_code = None
            if edits:
                new_code, failures, applied = self.apply_edits(current, edits)
            else:
                failures = ["no REPLACE blocks parsed"]
                full = self.extract_full_file(text)
                if full and full != current:
                    new_code = full
                    failures = None
                    applied = ["full-file replacement"]

            if failures:
                feedback.append("Your previous edit proposal could not be applied:")
                feedback.append("\n".join(failures))
                feedback.append("Fix the OLD blocks so they match the current file exactly.")
                continue

            current = new_code
            self._write_model(path, current, newline)

            if on_status:
                on_status("Iteration %d/%d: compiling..." % (it, max_iterations))
            ok, output = compile_java(model_file)
            last_compile = output
            last_diff = self._make_diff(orig, current)

            if ok:
                if on_status:
                    on_status("Applied and compiled successfully.")
                return {
                    "status": "ok",
                    "iterations": it,
                    "applied": applied,
                    "diff": last_diff,
                    "compile": output,
                    "backup": backup,
                    "model_file": model_file,
                }

            feedback.append(
                "Compilation errors after applying your edits "
                "(file as currently modified):"
            )
            feedback.append(output.strip())
            feedback.append("Fix the errors and output corrected REPLACE blocks.")

        # Give up: restore the original so the model is not left broken.
        self._write_model(path, orig, newline)
        return {
            "status": "error",
            "error": "Could not get a compiling model after %d iterations; "
                     "original file restored." % max_iterations,
            "diff": last_diff,
            "compile": last_compile,
            "backup": backup,
            "model_file": model_file,
        }

    def test_connection(self, model: Optional[str] = None) -> Dict:
        """Diagnose API connectivity and report which models are available.

        Makes a real network call so failures surface the exact cause
        (invalid key, model not accessible, network problem, etc.).
        """
        model = model or self.model_name
        info = {
            "status": "unknown",
            "configured_model": model,
            "endpoint": "https://generativelanguage.googleapis.com/",
        }

        # List models available to this API key (best signal for free-tier access).
        try:
            names = []
            for m in self.client.models.list():
                names.append(m.name.removeprefix("models/"))
            info["available_models"] = names
        except Exception as e:
            info["model_list_error"] = str(e)

        try:
            response = self.client.models.generate_content(
                model=model,
                contents="Reply with exactly: OK",
                config=types.GenerateContentConfig(max_output_tokens=8),
            )
            info["status"] = "ok"
            info["response"] = (response.text or "").strip()[:80]
        except Exception as e:
            info["status"] = "error"
            info["error"] = str(e)
        return info


def main():
    """Command-line interface for the ArtiSynth LLM Modifier."""
    parser = argparse.ArgumentParser(
        description="Modify ArtiSynth models using Gemini LLM"
    )
    parser.add_argument(
        "model_file",
        nargs="?",
        help="Path to ArtiSynth Java model file or model code snippet"
    )
    parser.add_argument(
        "modification",
        nargs="?",
        help="Description of the modification you want to make"
    )
    parser.add_argument(
        "--api-key",
        help="Google Gemini API key (or set GOOGLE_API_KEY env var)"
    )
    parser.add_argument(
        "--model",
        help="Model name to use (default: the free Gemini model, or ARTISYNTH_LLM_MODEL env var)"
    )
    parser.add_argument(
        "--test-connection",
        action="store_true",
        help="Diagnose API connectivity and list models available to your key"
    )
    parser.add_argument(
        "--output",
        help="Save response to JSON file"
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Enter interactive mode for follow-up questions"
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Have the AI implement the changes: edit the file, compile, and fix errors"
    )
    
    args = parser.parse_args()
    
    try:
        modifier = ArtiSynthLLMModifier(api_key=args.api_key, model=args.model)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    if args.test_connection:
        print("Diagnosing Gemini API connection...")
        print(f"   Model: {modifier.model_name}")
        print(f"   Endpoint: https://generativelanguage.googleapis.com/")
        print("-" * 60)
        info = modifier.test_connection(model=args.model)
        if info.get("available_models"):
            print("Models available to your key:")
            for name in info["available_models"]:
                print(f"   - {name}")
        if info.get("model_list_error"):
            print(f"Could not list models: {info['model_list_error']}")
        print("-" * 60)
        if info["status"] == "ok":
            print(f"Connection OK! Model '{info['configured_model']}' responded: {info.get('response')!r}")
            return
        print(f"Connection FAILED: {info.get('error', 'unknown error')}")
        print("\nCommon fixes:")
        print("  - Check the API key is valid: https://aistudio.google.com/apikey")
        print("  - Make sure it's an AI Studio (free tier) key, not a Vertex AI key")
        print(f"  - Try a different model, e.g.: python artisynth_llm_modifier.py --test-connection --model {DEFAULT_MODEL}")
        print("    (pick from the 'Models available' list above if it was shown)")
        return

    if not args.model_file or not args.modification:
        print("Error: model_file and modification are required")
        print("  (or use --test-connection to diagnose the API connection)")
        sys.exit(1)

    if args.apply:
        print("AI is implementing the changes directly (edit -> compile -> fix)...")
        print("-" * 60)
        print("WARNING: This compiles into ArtiSynth's shared 'classes/' directory.")
        print("         Use an existing model as your base; avoid class names that")
        print("         collide with ArtiSynth classes. A .bak backup is written.")
        print("-" * 60)
        result = modifier.apply_modification(
            args.model_file, args.modification,
            on_status=lambda msg: print(f"   {msg}"))
        print("=" * 60)
        if result["status"] == "ok":
            print("Applied and compiled successfully!")
            print(f"   Iterations used: {result['iterations']}")
            print(f"   Backup saved: {result['backup']}")
            if result.get("diff"):
                print("\n--- DIFF ---\n" + result["diff"])
            if result.get("compile") and result["compile"].strip():
                print("\n--- COMPILER OUTPUT ---\n" + result["compile"])
        else:
            print(f"{result.get('error', 'Failed')}")
            if result.get("diff"):
                print("\n--- DIFF (last attempt) ---\n" + result["diff"])
            if result.get("compile") and result["compile"].strip():
                print("\n--- LAST COMPILE OUTPUT ---\n" + result["compile"])
            print(f"\nOriginal model restored: {args.model_file}.bak")
        return
    
    print("Processing your ArtiSynth model modification request...")
    print("-" * 60)
    
    result = modifier.modify_model(args.model_file, args.modification)
    
    if result["status"] == "error":
        print(f"Error: {result['message']}")
        sys.exit(1)
    
    print("Modification Suggestion")
    print("=" * 60)
    
    if "analysis" in result:
        print("\nANALYSIS:")
        print(result["analysis"])
    
    if "code_changes" in result:
        print("\nCODE CHANGES:")
        print(result["code_changes"])
    
    if "explanation" in result:
        print("\nEXPLANATION:")
        print(result["explanation"])
    
    print("\n" + "=" * 60)
    
    # Save to file if requested
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"Response saved to {args.output}")
    
    # Interactive mode
    if args.interactive:
        print("\nEntering interactive mode. Ask follow-up questions (type 'exit' to quit):\n")
        while True:
            try:
                question = input("You: ").strip()
                if question.lower() in ['exit', 'quit', 'q']:
                    break
                if question:
                    response = modifier.ask_followup(question)
                    print(f"\nAssistant: {response}\n")
            except KeyboardInterrupt:
                break


if __name__ == "__main__":
    main()
