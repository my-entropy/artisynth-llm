# ArtiSynth LLM Model Modifier

A powerful Python tool that leverages Google's free Gemini API to help you modify ArtiSynth biomechanical simulation models using natural language. Simply describe the changes you want to make, and the AI will suggest specific Java code modifications using ArtiSynth's APIs.

## Features

- **Free API Access**: Uses Google's free Gemini API with generous rate limits
- **ArtiSynth Expert Mode**: LLM trained with comprehensive ArtiSynth API documentation
- **Multi-turn Conversations**: Ask follow-up questions to refine suggestions
- **Multiple Interfaces**: CLI tool, Python library, and examples
- **JSON Output**: Save suggestions for review and documentation
- **Interactive Mode**: Real-time conversation with the AI about your model

## What You Can Do

This tool helps you:

- Add or modify rigid bodies with specific properties
- Add finite element (FEM) models and deformable bodies
- Implement joint constraints and contact forces
- Adjust material properties for soft tissue simulation
- Add muscles and actuators for biomechanical models
- Configure simulation parameters
- Debug and optimize existing models
- Learn ArtiSynth best practices

## Quick Start

### 1. Install Dependencies

```bash
pip install google-genai
```

### 2. Get Free Gemini API Key

1. Visit [Google AI Studio](https://aistudio.google.com/apikey)
2. Click "Get API Key"
3. Copy your API key

### 3. Set Environment Variable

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

### 4. Use the Tool

```bash
python artisynth_llm_modifier.py mymodel.java "Add damping to all rigid bodies"
```

## Usage Examples

### Command-Line Interface

```bash
# Basic usage
python artisynth_llm_modifier.py model.java "Add a second rigid body"

# Save results to JSON
python artisynth_llm_modifier.py model.java "Modify constraints" --output result.json

# Interactive mode for follow-up questions
python artisynth_llm_modifier.py model.java "Add FEM model" --interactive

# Provide API key directly
python artisynth_llm_modifier.py model.java "Change materials" --api-key "sk-..."
```

### Python API

```python
from artisynth_llm_modifier import ArtiSynthLLMModifier

# Initialize
modifier = ArtiSynthLLMModifier()

# Get modification suggestion
result = modifier.modify_model(
    "path/to/MyModel.java",
    "Add a muscle model for the biceps"
)

# Access results
print("Analysis:", result["analysis"])
print("Code Changes:", result["code_changes"])
print("Explanation:", result["explanation"])

# Ask follow-up questions
followup = modifier.ask_followup("How do I set the muscle activation?")
print(followup)
```

### Run Examples

```bash
# Run all examples
python examples.py

# Run specific example
python examples.py 1  # Simple modification
python examples.py 2  # FEM modification
python examples.py 3  # Interactive session
python examples.py 4  # Joint constraints
```

## Project Structure

```
artisynth_core/
├── artisynth_llm_modifier.py   # Main tool (use this!)
├── examples.py                  # Example usage patterns
├── SETUP_GUIDE.md              # Detailed setup instructions
├── README_ARTISYNTH_LLM.md     # This file
└── .env.example                # Environment variable template
```

## Tool Components

### ArtiSynthLLMModifier Class

Main class handling all interactions with Gemini API.

**Methods:**
- `__init__(api_key)` - Initialize with API key
- `modify_model(model_file, modification_request)` - Get modification suggestions
- `ask_followup(question)` - Ask follow-up questions about previous suggestion

**Example:**
```python
modifier = ArtiSynthLLMModifier(api_key="your-key")
result = modifier.modify_model("MyModel.java", "Add damping")
```

### Command-Line Arguments

```
positional arguments:
  model_file              Path to Java model file or code snippet
  modification            Description of desired changes

optional arguments:
  --api-key              Google Gemini API key
  --output               Save JSON response to file
  --interactive          Enable interactive follow-up questions
```

## ArtiSynth API Quick Reference

### Common Classes

| Class | Purpose | Example |
|-------|---------|---------|
| `RootModel` | Base class for models | `extends RootModel` |
| `RigidBody` | Rigid body component | `new RigidBody("body1")` |
| `FemModel3d` | Finite element model | `new FemModel3d("fem1")` |
| `Particle` | Point mass | `new Particle(mass, pos)` |
| `LinearMaterial` | Linear elastic material | Material properties |

### Common Methods

```java
// Adding components
addRigidBody(body);
addModel(femModel);
addMesh(meshObject);

// Setting properties
body.setMass(mass);
body.setPosition(new Point3d(x, y, z));
body.setVelocity(new Vector3d(vx, vy, vz));

// Constraints
addConstraint(constraint);
addContact(body1, body2);

// Simulation
setMaxStepSize(dt);
setGravity(new Vector3d(0, -9.81, 0));
```

## Tips for Best Results

1. **Provide Full Context**: Include the entire model code or relevant sections
2. **Be Specific**: Describe exactly what you want to change
3. **Include Errors**: If you get compilation errors, ask about them
4. **Use Follow-ups**: Interactive mode helps refine suggestions
5. **Review First**: Always review AI suggestions before applying them
6. **Learn from Explanations**: Read the explanations to understand ArtiSynth better

## API Key Security

- **Never commit** API keys to version control
- **Use environment variables** for development
- **Use .env files** but add `.env` to `.gitignore`
- **Rotate keys** if accidentally exposed
- **Use least privilege** - API key shouldn't need extra permissions

## Configuration

### Environment Variables

```bash
GOOGLE_API_KEY=your-api-key-here
```

### .env File

Create `.env` in the artisynth_core directory:

```
GOOGLE_API_KEY=your-api-key-here
```

Then in your Python code:

```python
from dotenv import load_dotenv
load_dotenv()
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `GOOGLE_API_KEY not provided` | Set environment variable or pass `--api-key` |
| `google-genai not installed` | Run `pip install google-genai` |
| `Failed to connect to Gemini API` | Check internet connection and API key validity |
| Rate limit exceeded | Wait a minute, free tier is 60 requests/min |

## API Limits (Free Tier)

- **Requests per minute**: 60
- **Tokens per minute**: 1,000,000
- **Max output tokens**: 2,048
- **Daily limit**: Generous (essentially unlimited)

## Learning Resources

- [ArtiSynth Official Documentation](https://www.artisynth.org/doc)
- [ArtiSynth API Javadocs](https://www.artisynth.org/doc/html/index.html)
- [ArtiSynth Tutorials](https://www.artisynth.org/doc/html/tutorials.html)
- [Google Gemini API Docs](https://ai.google.dev/docs)
- [ArtiSynth GitHub Repository](https://github.com/artisynth/artisynth_core)

## Workflow Example

1. **Start with your model**:
   ```bash
   python artisynth_llm_modifier.py MyModel.java "Add contact forces"
   ```

2. **Review the suggestion**: Check `code_changes` section

3. **Ask clarifications** (interactive mode):
   ```bash
   python artisynth_llm_modifier.py MyModel.java "Add contact forces" --interactive
   ```
   Then ask follow-up questions

4. **Manually integrate** the suggested code into your Java file

5. **Test and validate** in ArtiSynth

6. **Iterate** with more modifications as needed

## Advanced Usage

### Batch Processing

```python
models = ["model1.java", "model2.java", "model3.java"]
modifications = [
    "Add damping",
    "Add FEM model",
    "Add constraints"
]

modifier = ArtiSynthLLMModifier()

for model, mod in zip(models, modifications):
    result = modifier.modify_model(model, mod)
    print(f"{model}: {result['status']}")
```

### Custom Temperature Settings

All Gemini API calls go through the `_generate()` method in `artisynth_llm_modifier.py`.
Adjust `temperature` there to change behavior:

```python
response = modifier._generate(
    prompt,
    max_output_tokens=2048,
    temperature=0.3,  # Lower = more deterministic
)
```

## License

This tool is provided as-is. Always review LLM-generated code before using in production.

## Contributing

Found a bug or have a feature request? Let us know!

## Support

For issues with:
- **ArtiSynth**: See [ArtiSynth Documentation](https://www.artisynth.org)
- **Gemini API**: See [Google AI Support](https://ai.google.dev/support)
- **This Tool**: Check SETUP_GUIDE.md or examples.py

---

**Happy modeling!**

Questions? Check the [ArtiSynth Documentation](https://www.artisynth.org/doc) or run the examples to see how everything works.
