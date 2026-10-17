#!/usr/bin/env python3
"""
Example usage of ArtiSynthLLMModifier for common modification tasks.
"""

import os
import sys
from artisynth_llm_modifier import ArtiSynthLLMModifier


def example_1_simple_modification():
    """Example 1: Simple model modification."""
    print("\n" + "="*70)
    print("EXAMPLE 1: Simple Rigid Body Modification")
    print("="*70)
    
    model_code = """
public class SimpleModel extends RootModel {
    public void build(String[] args) throws IOException {
        setMaxStepSize(0.01);
        
        RigidBody body = new RigidBody("box");
        body.setMass(1.0);
        body.setPosition(new Point3d(0, 0, 0));
        addRigidBody(body);
    }
}
"""
    
    modifier = ArtiSynthLLMModifier()
    result = modifier.modify_model(
        model_code,
        "Add a second rigid body that interacts with the first one, and add damping"
    )
    
    print("\nAnalysis:")
    print(result.get("analysis", "N/A"))
    print("\nCode Changes:")
    print(result.get("code_changes", "N/A"))
    print("\nExplanation:")
    print(result.get("explanation", "N/A"))


def example_2_fem_modification():
    """Example 2: FEM model modification."""
    print("\n" + "="*70)
    print("EXAMPLE 2: Add FEM Components to Existing Model")
    print("="*70)
    
    model_code = """
public class BiomechanicalModel extends RootModel {
    public void build(String[] args) throws IOException {
        // Rigid skeleton
        RigidBody femur = new RigidBody("femur");
        femur.setMass(5.0);
        addRigidBody(femur);
        
        RigidBody tibia = new RigidBody("tibia");
        tibia.setMass(3.0);
        addRigidBody(tibia);
    }
}
"""
    
    modifier = ArtiSynthLLMModifier()
    result = modifier.modify_model(
        model_code,
        "Add a FEM model for muscles and soft tissue, with appropriate material properties"
    )
    
    print("\nSuggestion received:")
    if result["status"] == "success":
        print(result.get("code_changes", "N/A")[:500] + "...")
    else:
        print(f"Error: {result.get('message', 'Unknown error')}")


def example_3_interactive_session():
    """Example 3: Interactive session with follow-up questions."""
    print("\n" + "="*70)
    print("EXAMPLE 3: Interactive Modification Session")
    print("="*70)
    
    model_code = """
public class ContactModel extends RootModel {
    public void build(String[] args) throws IOException {
        // Create a ground plane
        RigidBody ground = new RigidBody("ground");
        ground.setStatic(true);
        addRigidBody(ground);
        
        // Create a falling object
        RigidBody box = new RigidBody("box");
        box.setMass(2.0);
        box.setPosition(new Point3d(0, 5, 0));
        addRigidBody(box);
    }
}
"""
    
    modifier = ArtiSynthLLMModifier()
    
    # Initial modification
    print("\n1️⃣  Initial Request: Add collision detection and contact forces")
    result = modifier.modify_model(
        model_code,
        "Add collision detection between the box and ground with contact forces"
    )
    
    if result["status"] == "success":
        print("\n✓ Received suggestion")
        print(result.get("analysis", "")[:300] + "...")
        
        # Follow-up question
        print("\n2️⃣  Follow-up Question: How do I adjust friction?")
        followup = modifier.ask_followup(
            "How do I adjust the friction coefficient for the contact interaction?"
        )
        print(followup[:500] + "...")
        
        # Another follow-up
        print("\n3️⃣  Follow-up Question: How to add restitution?")
        followup2 = modifier.ask_followup(
            "Can we also add coefficient of restitution for bouncing?"
        )
        print(followup2[:500] + "...")
    else:
        print(f"Error: {result.get('message', 'Unknown error')}")


def example_4_constraint_modification():
    """Example 4: Adding constraints to a model."""
    print("\n" + "="*70)
    print("EXAMPLE 4: Add Joint Constraints")
    print("="*70)
    
    model_code = """
public class JointModel extends RootModel {
    public void build(String[] args) throws IOException {
        RigidBody link1 = new RigidBody("link1");
        link1.setMass(1.0);
        addRigidBody(link1);
        
        RigidBody link2 = new RigidBody("link2");
        link2.setMass(1.0);
        link2.setPosition(new Point3d(1, 0, 0));
        addRigidBody(link2);
    }
}
"""
    
    modifier = ArtiSynthLLMModifier()
    result = modifier.modify_model(
        model_code,
        "Connect the two links with a revolute joint that allows rotation only around the Y-axis"
    )
    
    if result["status"] == "success":
        print("\nModification suggestion:")
        print(result.get("code_changes", "N/A"))
    else:
        print(f"Error: {result.get('message')}")


def main():
    """Run all examples."""
    print("\n" + "🤖 ArtiSynth LLM Modifier - Examples" + "\n")
    
    # Check if API key is set
    if not (os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")):
        print("❌ Error: GOOGLE_API_KEY environment variable not set")
        print("\nPlease set your API key first:")
        print("  Windows: set GOOGLE_API_KEY=your-key-here")
        print("  Linux/Mac: export GOOGLE_API_KEY=your-key-here")
        print("\nOr create a .env file in the artisynth_core directory")
        sys.exit(1)
    
    # Run examples based on command-line arguments
    if len(sys.argv) > 1:
        example_num = sys.argv[1]
        examples = {
            "1": example_1_simple_modification,
            "2": example_2_fem_modification,
            "3": example_3_interactive_session,
            "4": example_4_constraint_modification,
        }
        
        if example_num in examples:
            examples[example_num]()
        else:
            print(f"Example {example_num} not found. Available: 1, 2, 3, 4")
    else:
        # Run all
        print("Running all examples (this may take a minute)...\n")
        example_1_simple_modification()
        example_2_fem_modification()
        example_3_interactive_session()
        example_4_constraint_modification()
        
        print("\n" + "="*70)
        print("✅ All examples completed!")
        print("="*70)


if __name__ == "__main__":
    main()
