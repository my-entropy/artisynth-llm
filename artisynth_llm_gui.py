#!/usr/bin/env python3
# Copyright (c) 2026, by the Authors: my-entropy
#
# This software is freely available under a 2-clause BSD license. Please see
# the LICENSE file in the ArtiSynth distribution directory for details.
"""
ArtiSynth LLM Model Modifier - Interactive GUI Wrapper
Provides a user-friendly graphical interface for non-technical users.
"""

import os
import sys
import json
import threading
import queue
from pathlib import Path
from typing import Optional, Dict

try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, scrolledtext
except ImportError:
    print("Error: tkinter not available. Tkinter should be included with Python.")
    sys.exit(1)

from artisynth_llm_modifier import (
    ArtiSynthLLMModifier, DEFAULT_MODEL, save_api_key, save_env_var)


class ArtiSynthLLMGUI:
    """Graphical user interface for ArtiSynth LLM Model Modifier."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("ArtiSynth LLM Model Modifier")
        self.root.geometry("900x750")
        self.root.minsize(820, 700)
        self.root.resizable(True, True)
        
        self._configure_style()
        
        self.modifier = None
        self.last_result = None
        self.api_key = None  # Store API key
        self.model_name = os.getenv("ARTISYNTH_LLM_MODEL", DEFAULT_MODEL)
        self.apply_queue = queue.Queue()
        self.apply_thread = None
        
        self._setup_ui()
        self._load_api_key()
    
    def _configure_style(self):
        """Apply a neutral colour palette to the ttk widgets."""
        palette = {
            "bg":        "#E6EAEF",  # cool light gray
            "surface":   "#FFFFFF",  # raised surfaces / text areas
            "text":      "#1B2026",  # near-black body text
            "muted":     "#5A6472",  # muted gray
            "accent":    "#2F4356",  # deep slate blue
            "accent_hi": "#45607E",  # hover state
        }

        style = ttk.Style(self.root)
        style.theme_use("clam")

        style.configure(".", background=palette["bg"], foreground=palette["text"])
        style.configure("TFrame", background=palette["bg"])
        style.configure("TLabel", background=palette["bg"], foreground=palette["text"])
        style.configure(
            "TButton",
            background=palette["surface"],
            foreground=palette["text"],
            bordercolor=palette["accent"],
            lightcolor=palette["surface"],
            darkcolor=palette["accent"],
            padding=6,
            relief="flat",
        )
        style.map(
            "TButton",
            background=[("active", palette["accent_hi"]), ("pressed", palette["accent"])],
            foreground=[("active", "#FFFFFF"), ("pressed", "#FFFFFF")],
        )
        style.configure("TNotebook", background=palette["bg"], borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background=palette["bg"],
            foreground=palette["text"],
            padding=(12, 6),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", palette["accent"])],
            foreground=[("selected", "#FFFFFF")],
        )
        style.configure(
            "TEntry",
            fieldbackground=palette["surface"],
            foreground=palette["text"],
        )
        style.configure(
            "TScrollbar",
            background=palette["accent_hi"],
            troughcolor=palette["bg"],
            bordercolor=palette["bg"],
        )

        self.root.configure(background=palette["bg"])
    
    def _setup_ui(self):
        """Setup the user interface."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # Header
        header = ttk.Label(main_frame, text="ArtiSynth LLM Model Modifier", 
                          font=("Arial", 14, "bold"))
        header.grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        
        # Model file selection
        ttk.Label(main_frame, text="1. Select Model File:", 
                 font=("Arial", 10, "bold")).grid(row=1, column=0, sticky=tk.W, pady=(10, 5))
        
        file_frame = ttk.Frame(main_frame)
        file_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=(10, 5))
        file_frame.columnconfigure(0, weight=1)
        
        self.file_path = tk.StringVar(value="No file selected")
        self.file_label = ttk.Label(file_frame, text=self.file_path.get(), 
                                    foreground="gray", wraplength=400)
        self.file_label.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        self.file_path.trace('w', self._on_file_change)
        
        ttk.Button(file_frame, text="Browse...", 
                  command=self._select_file).grid(row=0, column=1)
        
        ttk.Button(file_frame, text="Paste Code", 
                  command=self._paste_code).grid(row=0, column=2, padx=(5, 0))
        
        # Modification request
        ttk.Label(main_frame, text="2. Describe the Modification:", 
                 font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.NW, pady=(10, 5))
        
        self.modification_text = scrolledtext.ScrolledText(main_frame, height=5, wrap=tk.WORD)
        self.modification_text.grid(row=2, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), 
                                   pady=(10, 5), padx=(5, 0))
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 10))
        
        ttk.Button(button_frame, text="Get Suggestion", 
                  command=self._get_suggestion).pack(side=tk.LEFT, padx=5)
        
        self.apply_button = ttk.Button(button_frame, text="Apply & Compile", 
                  command=self._apply_and_compile)
        self.apply_button.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Ask Follow-up", 
                  command=self._ask_followup).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Save Result", 
                  command=self._save_result).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Clear", 
                  command=self._clear_all).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Settings", 
                  command=self._open_settings).pack(side=tk.LEFT, padx=5)
        
        # Results display
        ttk.Label(main_frame, text="3. AI Suggestions:", 
                 font=("Arial", 10, "bold")).grid(row=4, column=0, sticky=tk.NW, pady=(10, 5))
        
        self.result_notebook = ttk.Notebook(main_frame)
        self.result_notebook.grid(row=4, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), 
                                 pady=(10, 5), padx=(5, 0))
        
        # Details tab (combined analysis + explanation)
        details_frame = ttk.Frame(self.result_notebook)
        self.result_notebook.add(details_frame, text="Details")
        
        details_frame.columnconfigure(0, weight=1)
        details_frame.rowconfigure(1, weight=1)
        
        ttk.Label(details_frame, text="Analysis & Explanation",
                 font=("Arial", 9, "bold")).grid(
                     row=0, column=0, sticky=tk.W, padx=5, pady=(5, 0))
        self.details_text = scrolledtext.ScrolledText(details_frame, height=15, wrap=tk.WORD)
        self.details_text.grid(
            row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=(0, 5))
        
        # Code changes tab
        code_frame = ttk.Frame(self.result_notebook)
        self.result_notebook.add(code_frame, text="Code Changes")
        
        self.code_text = scrolledtext.ScrolledText(code_frame, height=15, wrap=tk.NONE, 
                                                   font=("Courier", 9))
        self.code_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, text=self.status_var.get(), 
                              relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        self.status_var.trace('w', lambda *args: status_bar.config(text=self.status_var.get()))
    
    def _on_file_change(self, *args):
        """Update file label when path changes."""
        self.file_label.config(text=self.file_path.get(), foreground="black")
    
    def _load_api_key(self):
        """Load the API key from the environment. Does not prompt."""
        self.api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        if self.api_key:
            self._status("API key found")
        else:
            self._status("No API key set - use Settings to add one")
        return bool(self.api_key)

    def _prompt_for_api_key(self):
        """Prompt the user to enter an API key (only when one is needed)."""
        api_key_window = tk.Toplevel(self.root)
        api_key_window.title("API Key Required")
        api_key_window.geometry("500x300")
        api_key_window.transient(self.root)
        api_key_window.grab_set()
        
        # Center the window
        api_key_window.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (api_key_window.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (api_key_window.winfo_height() // 2)
        api_key_window.geometry(f"+{x}+{y}")
        
        # Instructions
        frame = ttk.Frame(api_key_window, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Gemini API Key Required", 
                 font=("Arial", 12, "bold")).pack(pady=(0, 10))
        
        instructions = ttk.Label(frame, text=
            "No GOOGLE_API_KEY environment variable found.\n\n"
            "Enter your API key below, or:\n"
            "1. Get a free key at: https://aistudio.google.com/apikey\n"
            "2. Set environment variable: set GOOGLE_API_KEY=your-key",
            justify=tk.LEFT, wraplength=400)
        instructions.pack(pady=(0, 15))
        
        ttk.Label(frame, text="API Key:").pack(anchor=tk.W)
        
        api_key_entry = ttk.Entry(frame, show="*", width=40)
        api_key_entry.pack(fill=tk.X, pady=(5, 15))
        api_key_entry.focus()
        
        def save_api_key_local():
            key = api_key_entry.get().strip()
            if key:
                self.api_key = key
                save_api_key(key)
                self._status("API key set!")
                api_key_window.destroy()
            else:
                messagebox.showwarning("Empty Key", "Please enter an API key.")
        
        def cancel():
            api_key_window.destroy()
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="Use This Key", 
                  command=save_api_key_local).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", 
                  command=cancel).pack(side=tk.LEFT, padx=5)
        
        # Allow Enter key to submit
        api_key_entry.bind('<Return>', lambda e: save_api_key_local())
    
    def _select_file(self):
        """Open file dialog to select model file."""
        filetypes = [
            ("Java files", "*.java"),
            ("All files", "*.*")
        ]
        filename = filedialog.askopenfilename(filetypes=filetypes)
        if filename:
            self.file_path.set(filename)
    
    def _paste_code(self):
        """Open dialog to paste code directly."""
        paste_window = tk.Toplevel(self.root)
        paste_window.title("Paste Model Code")
        paste_window.geometry("600x400")
        
        ttk.Label(paste_window, text="Paste your model code below:", 
                 font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        def save_code():
            code = code_text.get(1.0, tk.END).strip()
            if code:
                self.file_path.set("[Pasted Code]")
                self._pasted_code = code
                paste_window.destroy()
            else:
                messagebox.showwarning("Empty Code", "Please paste some code first.")
        
        # Pack the button at the bottom first so the expanding text area can't
        # push it off the window and clip its label.
        button_frame = ttk.Frame(paste_window)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        ttk.Button(button_frame, text="Use This Code",
                  command=save_code).pack(side=tk.RIGHT)
        
        code_text = scrolledtext.ScrolledText(paste_window, wrap=tk.WORD)
        code_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 5))
    
    def _get_suggestion(self):
        """Get modification suggestion from LLM."""
        modification = self.modification_text.get(1.0, tk.END).strip()
        
        if not modification:
            messagebox.showwarning("Empty Request", "Please enter a modification request.")
            return
        
        file_path = self.file_path.get()
        if file_path == "No file selected" and not hasattr(self, '_pasted_code'):
            messagebox.showwarning("No Model", "Please select a model file or paste code.")
            return
        
        # Get model code
        if hasattr(self, '_pasted_code'):
            model_code = self._pasted_code
        else:
            try:
                with open(file_path, 'r') as f:
                    model_code = f.read()
            except Exception as e:
                messagebox.showerror("Error", f"Could not read file: {e}")
                return
        
        # Initialize modifier if needed
        if not self.modifier:
            try:
                self._status("Initializing LLM...")
                self.modifier = ArtiSynthLLMModifier(api_key=self.api_key, model=self.model_name)
            except ValueError as e:
                messagebox.showerror("API Key Error", str(e))
                self.api_key = None  # Reset key on error
                self._prompt_for_api_key()  # Ask for key again
                return
            except Exception as e:
                messagebox.showerror("Connection Error", 
                    f"Failed to connect to Gemini API:\n\n{str(e)}\n\n"
                    "Check:\n1. API key is valid\n2. Internet connection\n3. API key has access")
                return
        
        # Get suggestion
        try:
            self._status("Getting suggestion from Gemini AI...")
            self.root.update()
            
            result = self.modifier.modify_model(model_code, modification)
            
            if result["status"] == "error":
                detail = result.get("error") or result.get("message", "Unknown error")
                messagebox.showerror("Error", f"Gemini API error:\n\n{detail}")
                self._status("Error: " + str(detail)[:80])
                return
            
            self.last_result = result
            
            # Display results
            analysis = result.get("analysis", "")
            explanation = result.get("explanation", "")
            parts = []
            if analysis:
                parts.append("Analysis:\n" + analysis)
            if explanation:
                parts.append("Explanation:\n" + explanation)
            details = "\n\n".join(parts) if parts else "No details available"
            
            self.details_text.config(state=tk.NORMAL)
            self.details_text.delete(1.0, tk.END)
            self.details_text.insert(tk.END, details)
            self.details_text.config(state=tk.DISABLED)
            
            self.code_text.config(state=tk.NORMAL)
            self.code_text.delete(1.0, tk.END)
            self.code_text.insert(tk.END, result.get("code_changes", "No code changes"))
            self.code_text.config(state=tk.DISABLED)
            
            self._status("Suggestion received!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to get suggestion: {e}")
            self._status(f"Error: {str(e)}")
    
    def _ensure_modifier(self):
        """Initialize the LLM modifier if needed; returns True on success."""
        if not self.modifier:
            try:
                self._status("Initializing LLM...")
                self.modifier = ArtiSynthLLMModifier(api_key=self.api_key, model=self.model_name)
                return True
            except ValueError as e:
                messagebox.showerror("API Key Error", str(e))
                self.api_key = None  # Reset key on error
                self._prompt_for_api_key()  # Ask for key again
                return False
            except Exception as e:
                messagebox.showerror("Connection Error", 
                    f"Failed to connect to Gemini API:\n\n{str(e)}\n\n"
                    "Check:\n1. API key is valid\n2. Internet connection\n3. API key has access")
                return False
        return True
    
    def _apply_and_compile(self):
        """Have the AI implement the requested changes directly, then compile."""
        modification = self.modification_text.get(1.0, tk.END).strip()
        if not modification:
            messagebox.showwarning("Empty Request", "Please enter a modification request.")
            return
        
        file_path = self.file_path.get()
        if file_path in ("No file selected", "[Pasted Code]"):
            messagebox.showwarning("No Model File",
                "Applying changes requires a real model file on disk.\n"
                "Please use Browse... to select a .java file.")
            return
        
        if not os.path.isfile(file_path):
            messagebox.showerror("File Not Found", f"Could not find: {file_path}")
            return
        
        if not self._ensure_modifier():
            return
        
        if not messagebox.askyesno("Confirm Changes",
                f"This will modify:\n{file_path}\n\n"
                f"A backup will be saved as:\n{file_path}.bak\n\n"
                "The AI will edit the file, compile it, and fix any errors.\n\n"
                "Note: this compiles into ArtiSynth's shared 'classes' directory. "
                "Use an existing model as your base and avoid class names that "
                "collide with ArtiSynth classes.\n\n"
                "Continue?"):
            return
        
        self.apply_button.config(state=tk.DISABLED)
        self._status("AI is implementing the changes...")
        
        self.apply_thread = threading.Thread(
            target=self._apply_worker, args=(file_path, modification), daemon=True)
        self.apply_thread.start()
        self.root.after(150, self._poll_apply)
    
    def _apply_worker(self, file_path, request):
        """Background worker: runs the AI apply + compile loop, posts results."""
        try:
            result = self.modifier.apply_modification(
                file_path, request,
                on_status=lambda msg: self.apply_queue.put(("status", msg)))
            self.apply_queue.put(("result", result))
        except Exception as e:
            self.apply_queue.put(("result", {"status": "error", "error": str(e)}))
    
    def _poll_apply(self):
        """Main-thread poller that updates the UI from the worker queue."""
        try:
            while True:
                kind, payload = self.apply_queue.get_nowait()
                if kind == "status":
                    self._status(payload)
                elif kind == "result":
                    self._finish_apply(payload)
                    return
        except queue.Empty:
            pass
        if self.apply_thread is not None and self.apply_thread.is_alive():
            self.root.after(150, self._poll_apply)
    
    def _finish_apply(self, result):
        """Display the outcome of an AI apply/compile run."""
        self.apply_button.config(state=tk.NORMAL)
        
        diff = result.get("diff", "")
        if diff:
            self.details_text.config(state=tk.NORMAL)
            self.details_text.insert(tk.END, "\n\n--- Applied Diff ---\n" + diff)
            self.details_text.config(state=tk.DISABLED)
        self.result_notebook.select(0)  # switch to Details tab
        
        if result["status"] == "ok":
            self._status(f"Applied & compiled in {result['iterations']} iteration(s). "
                         f"Backup: {result['backup']}")
            messagebox.showinfo("Success",
                f"Model updated and compiles successfully.\n\n"
                f"Iterations used: {result['iterations']}\n"
                f"Backup saved: {result['backup']}")
        else:
            self._status("Apply failed")
            messagebox.showerror("Apply Failed",
                f"{result.get('error', 'Unknown error')}\n\n"
                f"See the Details tab for the last attempted changes.\n"
                f"Backup: {result.get('backup', 'n/a')}")
    
    def _ask_followup(self):
        """Ask a follow-up question."""
        if not self.modifier or not self.last_result:
            messagebox.showinfo("No Context", "Please get a suggestion first.")
            return
        
        followup_window = tk.Toplevel(self.root)
        followup_window.title("Ask Follow-up Question")
        followup_window.geometry("500x200")
        
        ttk.Label(followup_window, text="Ask a follow-up question:", 
                 font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        def send_question():
            question = question_text.get(1.0, tk.END).strip()
            if question:
                followup_window.destroy()
                self._status("Getting follow-up response...")
                self.root.update()
                
                try:
                    response = self.modifier.ask_followup(question)
                    
                    self.details_text.config(state=tk.NORMAL)
                    self.details_text.insert(tk.END, "\n\nFollow-up:\n" + response)
                    self.details_text.config(state=tk.DISABLED)
                    
                    self.result_notebook.select(0)  # Switch to Details tab
                    self._status("Response received!")
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to get response: {e}")
                    self._status(f"Error: {str(e)}")
        
        # Pack the button at the bottom first so the expanding text area can't
        # push it off the window and clip its label.
        button_frame = ttk.Frame(followup_window)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        ttk.Button(button_frame, text="Send",
                  command=send_question).pack(side=tk.RIGHT)
        
        question_text = scrolledtext.ScrolledText(followup_window, height=5, wrap=tk.WORD)
        question_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 5))
    
    def _save_result(self):
        """Save results to JSON file."""
        if not self.last_result:
            messagebox.showinfo("No Results", "Please get a suggestion first.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w') as f:
                    json.dump(self.last_result, f, indent=2)
                messagebox.showinfo("Success", f"Results saved to:\n{filename}")
                self._status(f"Saved to {Path(filename).name}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {e}")
    
    def _clear_all(self):
        """Clear all inputs and outputs."""
        self.file_path.set("No file selected")
        self.modification_text.delete(1.0, tk.END)
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete(1.0, tk.END)
        self.details_text.config(state=tk.DISABLED)
        self.code_text.config(state=tk.NORMAL)
        self.code_text.delete(1.0, tk.END)
        self.code_text.config(state=tk.DISABLED)
        self.last_result = None
        if hasattr(self, '_pasted_code'):
            del self._pasted_code
        self._status("Cleared")
    
    def _open_settings(self):
        """Open settings dialog to configure API key and model."""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Settings")
        settings_window.geometry("500x360")
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Center the window
        settings_window.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (settings_window.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (settings_window.winfo_height() // 2)
        settings_window.geometry(f"+{x}+{y}")
        
        frame = ttk.Frame(settings_window, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Settings", 
                 font=("Arial", 12, "bold")).pack(pady=(0, 20))
        
        # API Key setting
        ttk.Label(frame, text="Gemini API Key:", 
                 font=("Arial", 10)).pack(anchor=tk.W, pady=(0, 5))
        
        current_key = self.api_key if self.api_key else "Not set"
        display_key = current_key[:10] + "***" if current_key != "Not set" else "Not set"
        ttk.Label(frame, text=f"Current: {display_key}", 
                 foreground="gray").pack(anchor=tk.W, pady=(0, 10))
        
        ttk.Label(frame, text="New API Key (leave empty to keep current):", 
                 font=("Arial", 9)).pack(anchor=tk.W, pady=(0, 5))
        
        api_key_entry = ttk.Entry(frame, show="*", width=40)
        api_key_entry.pack(fill=tk.X, pady=(0, 15))
        
        # Model setting
        ttk.Label(frame, text="Model name:", 
                 font=("Arial", 10)).pack(anchor=tk.W, pady=(0, 5))
        ttk.Label(frame, text="Defaults to the free Gemini model. Enter a different model name to override.",
                 font=("Arial", 8), foreground="gray").pack(anchor=tk.W, pady=(0, 5))
        
        model_entry = ttk.Entry(frame, width=40)
        model_entry.insert(0, self.model_name)
        model_entry.pack(fill=tk.X, pady=(0, 15))
        
        def save_settings():
            new_key = api_key_entry.get().strip()
            new_model = model_entry.get().strip()
            changed = False
            if new_key:
                self.api_key = new_key
                save_api_key(new_key)
                changed = True
            if new_model and new_model != self.model_name:
                self.model_name = new_model
                save_env_var("ARTISYNTH_LLM_MODEL", new_model)
                changed = True
            if changed:
                self.modifier = None  # Reset modifier to force re-initialization
                messagebox.showinfo("Success", "Settings updated!")
                self._status("Settings updated")
            else:
                messagebox.showinfo("No Change", "Settings unchanged.")
            settings_window.destroy()
        
        def test_connection():
            """Test the API connection."""
            key = api_key_entry.get().strip() or self.api_key
            if not key:
                messagebox.showwarning("No Key", "Please set an API key first.")
                return
            
            model = model_entry.get().strip() or self.model_name
            try:
                self._status("Testing API connection...")
                settings_window.update()
                
                # Make a real network call (the constructor alone doesn't test anything)
                test_modifier = ArtiSynthLLMModifier(api_key=key, model=model)
                info = test_modifier.test_connection()
                if info["status"] == "ok":
                    messagebox.showinfo("Success",
                        f"API connection successful!\n\n"
                        f"Model '{info['configured_model']}' responded: {info.get('response')!r}")
                    self._status("Connection successful")
                else:
                    available = ""
                    if info.get("available_models"):
                        available = "\n\nModels available to your key:\n  " + "\n  ".join(
                            info["available_models"])
                    messagebox.showerror("Connection Failed",
                        f"{info.get('error', 'Unknown error')}{available}\n\n"
                        f"Configured model: {info['configured_model']}")
                    self._status("Connection failed")
                
            except Exception as e:
                messagebox.showerror("Connection Failed", 
                    f"Failed to connect:\n\n{str(e)}\n\nCheck:\n1. API key is correct\n2. Internet connection\n3. API has access")
                self._status("Connection failed")
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="Save", 
                  command=save_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Test Connection", 
                  command=test_connection).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", 
                  command=settings_window.destroy).pack(side=tk.LEFT, padx=5)
        
        api_key_entry.bind('<Return>', lambda e: save_settings())
        model_entry.bind('<Return>', lambda e: save_settings())
    
    def _status(self, message: str):
        """Update status bar."""
        self.status_var.set(message)


def main():
    """Run the GUI application."""
    root = tk.Tk()
    app = ArtiSynthLLMGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
