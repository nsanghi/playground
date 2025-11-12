#!/usr/bin/env python3
"""
Context Engineering Demo - Main Entry Point

Run demonstrations of effective context management techniques
for AI agents based on Anthropic's engineering blog.
"""

import sys
from src.context_engineering_demo import (
    demonstrate_prompt_optimization,
    demonstrate_jit_retrieval,
    demonstrate_compaction,
    demonstrate_sub_agents,
)


def print_header():
    """Print welcome header."""
    print("\n" + "=" * 80)
    print("CONTEXT ENGINEERING FOR AI AGENTS - DEMONSTRATION")
    print("Based on Anthropic's Blog Post")
    print("=" * 80)
    print()


def print_menu():
    """Print menu options."""
    print("Available Demonstrations:")
    print()
    print("  1. System Prompt Optimization")
    print("     - Structured prompts with XML tags and Markdown")
    print("     - Clear instructions at the right 'altitude'")
    print("     - Token-efficient tool guidance")
    print()
    print("  2. Just-In-Time Context Retrieval")
    print("     - Lightweight identifiers and metadata")
    print("     - Dynamic data loading on-demand")
    print("     - Massive token savings")
    print()
    print("  3. Compaction and Note-Taking")
    print("     - Conversation history summarization")
    print("     - External note persistence")
    print("     - Long-horizon task support")
    print()
    print("  4. Sub-Agent Architecture")
    print("     - Specialized agents for focused tasks")
    print("     - Condensed result summaries")
    print("     - Clean context management")
    print()
    print("  5. Run All Demonstrations")
    print()
    print("  0. Exit")
    print()


def run_demo(choice: str):
    """Run the selected demonstration."""
    demos = {
        "1": ("System Prompt Optimization", demonstrate_prompt_optimization),
        "2": ("Just-In-Time Context Retrieval", demonstrate_jit_retrieval),
        "3": ("Compaction and Note-Taking", demonstrate_compaction),
        "4": ("Sub-Agent Architecture", demonstrate_sub_agents),
    }

    if choice in demos:
        name, func = demos[choice]
        print(f"\nRunning: {name}\n")
        func()
        return True
    elif choice == "5":
        print("\nRunning all demonstrations...\n")
        for name, func in demos.values():
            print(f"\n{'=' * 80}")
            print(f"Starting: {name}")
            print(f"{'=' * 80}\n")
            func()
            print("\n" + "=" * 80)
            input("\nPress Enter to continue to next demo...")
        return True
    elif choice == "0":
        print("\nGoodbye!")
        return False
    else:
        print("\nInvalid choice. Please try again.")
        return True


def main():
    """Main entry point."""
    print_header()

    # If arguments provided, run specific demo
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg in ["1", "2", "3", "4", "5"]:
            run_demo(arg)
            return
        elif arg in ["--help", "-h"]:
            print("Usage: python main.py [demo_number]")
            print()
            print_menu()
            return

    # Interactive mode
    while True:
        print_menu()
        choice = input("Enter your choice (0-5): ").strip()
        print()

        if not run_demo(choice):
            break

        if choice != "0" and choice != "5":
            print("\n" + "=" * 80)
            input("\nPress Enter to return to menu...")
            print()


if __name__ == "__main__":
    main()
