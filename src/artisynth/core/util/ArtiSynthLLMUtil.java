/**
 * Copyright (c) 2026, by the Authors: my-entropy
 *
 * This software is freely available under a 2-clause BSD license. Please see
 * the LICENSE file in the ArtiSynth distribution directory for details.
 */
package artisynth.core.util;

import java.io.*;
import java.nio.file.*;
import java.util.*;

/**
 * Utility class for integrating the ArtiSynth LLM Model Modifier 
 * into ArtiSynth models. Non-technical users can call this to get AI assistance
 * with model modifications.
 * 
 * Usage in an ArtiSynth model:
 * 
 *   // Get modification suggestion
 *   String modelCode = readModelFile("path/to/MyModel.java");
 *   String request = "Add damping to all rigid bodies";
 *   String result = ArtiSynthLLMUtil.getModificationSuggestion(modelCode, request);
 *   System.out.println(result);
 * 
 * @author ArtiSynth Team
 */
public class ArtiSynthLLMUtil {
    
    /**
     * Gets a modification suggestion from the LLM for an ArtiSynth model.
     * This is a simple wrapper that calls the Python tool.
     * 
     * @param modelCode The Java code of the ArtiSynth model
     * @param request Description of desired modifications
     * @return JSON string with suggestion, code_changes, and explanation
     */
    public static String getModificationSuggestion(String modelCode, String request) {
        return getModificationSuggestion(modelCode, request, null);
    }
    
    /**
     * Gets a modification suggestion from the LLM.
     * 
     * @param modelCode The Java code of the ArtiSynth model
     * @param request Description of desired modifications
     * @param apiKey Optional API key (uses GOOGLE_API_KEY env var if null)
     * @return JSON string with suggestion, code_changes, and explanation
     */
    public static String getModificationSuggestion(String modelCode, String request, String apiKey) {
        try {
            // Create temporary files for code and request
            Path tempDir = Files.createTempDirectory("artisynth_llm_");
            Path codeFile = tempDir.resolve("model.java");
            Path requestFile = tempDir.resolve("request.txt");
            Path resultFile = tempDir.resolve("result.json");
            
            Files.write(codeFile, modelCode.getBytes());
            Files.write(requestFile, request.getBytes());
            
            // Build command
            List<String> command = new ArrayList<>();
            String pythonCmd = getPythonExecutable();
            command.add(pythonCmd);
            command.add(getModifierScriptPath());
            command.add(codeFile.toString());
            command.add(request);
            command.add("--output");
            command.add(resultFile.toString());
            
            // Add API key if provided
            if (apiKey != null && !apiKey.isEmpty()) {
                command.add("--api-key");
                command.add(apiKey);
            }
            
            // Execute Python script
            ProcessBuilder pb = new ProcessBuilder(command);
            pb.redirectErrorStream(true);
            Process process = pb.start();
            
            // Wait for completion (with timeout)
            int timeout = 60; // seconds
            if (!process.waitFor(timeout, java.util.concurrent.TimeUnit.SECONDS)) {
                process.destroy();
                return "{\"status\": \"error\", \"message\": \"Request timed out after \" + timeout + \" seconds\"}";
            }
            
            // Read result file
            if (Files.exists(resultFile)) {
                return new String(Files.readAllBytes(resultFile));
            } else {
                return "{\"status\": \"error\", \"message\": \"No result file generated\"}";
            }
            
        } catch (Exception e) {
            return "{\"status\": \"error\", \"message\": \"" + e.getMessage() + "\"}";
        }
    }
    
    /**
     * Launches the GUI for interactive modification.
     * This opens a user-friendly interface for non-technical users.
     */
    public static void launchGUI() {
        try {
            List<String> command = new ArrayList<>();
            String pythonCmd = getPythonExecutable();
            command.add(pythonCmd);
            command.add(getGUIScriptPath());
            
            ProcessBuilder pb = new ProcessBuilder(command);
            pb.start();
            
        } catch (Exception e) {
            System.err.println("Failed to launch GUI: " + e.getMessage());
        }
    }
    
    /**
     * Gets the Python executable path.
     * Checks for python3 first, then python.
     */
    private static String getPythonExecutable() {
        try {
            // Try python3 first
            ProcessBuilder pb = new ProcessBuilder("python3", "--version");
            pb.start().waitFor();
            return "python3";
        } catch (Exception e) {
            // Fall back to python
            return "python";
        }
    }
    
    /**
     * Gets the path to the Python modifier script.
     */
    private static String getModifierScriptPath() {
        // Try to find in ArtiSynth root directory
        String[] possiblePaths = {
            "artisynth_llm_modifier.py",
            "../artisynth_llm_modifier.py",
            "../../artisynth_llm_modifier.py",
        };
        
        for (String path : possiblePaths) {
            if (Files.exists(Paths.get(path))) {
                return Paths.get(path).toAbsolutePath().toString();
            }
        }
        
        // If not found, assume it's in PATH or current directory
        return "artisynth_llm_modifier.py";
    }
    
    /**
     * Gets the path to the GUI script.
     */
    private static String getGUIScriptPath() {
        String[] possiblePaths = {
            "artisynth_llm_gui.py",
            "../artisynth_llm_gui.py",
            "../../artisynth_llm_gui.py",
        };
        
        for (String path : possiblePaths) {
            if (Files.exists(Paths.get(path))) {
                return Paths.get(path).toAbsolutePath().toString();
            }
        }
        
        return "artisynth_llm_gui.py";
    }
    
    /**
     * Example usage - demonstrates how to use this class in an ArtiSynth model.
     */
    public static void main(String[] args) {
        System.out.println("ArtiSynth LLM Modifier - Java Integration Utility");
        System.out.println("====================================================");
        System.out.println();
        System.out.println("Usage in your ArtiSynth model:");
        System.out.println();
        System.out.println("  // Option 1: Get programmatic suggestion");
        System.out.println("  String modelCode = readModelFile(\"MyModel.java\");");
        System.out.println("  String request = \"Add damping\";");
        System.out.println("  String result = ArtiSynthLLMUtil.getModificationSuggestion(modelCode, request);");
        System.out.println("  System.out.println(result);");
        System.out.println();
        System.out.println("  // Option 2: Open interactive GUI");
        System.out.println("  ArtiSynthLLMUtil.launchGUI();");
        System.out.println();
        System.out.println("Launching GUI now...");
        launchGUI();
    }
}
