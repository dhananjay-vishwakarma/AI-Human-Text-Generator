import argparse
import os
from transformer.app import AcademicTextHumanizer, NLP_GLOBAL, download_nltk_resources
from nltk.tokenize import word_tokenize


def choose_file_interactive(directory: str):
    """List .txt files in directory and prompt the user to pick one."""
    txt_files = [f for f in os.listdir(directory) if f.lower().endswith('.txt')]
    if not txt_files:
        print("No .txt files found in the current directory.")
        return None

    print("Select a file to process:")
    for i, fname in enumerate(txt_files, start=1):
        print(f"  {i}) {fname}")

    while True:
        choice = input(f"Enter number (1-{len(txt_files)}) or 'q' to quit: ")
        if choice.lower() == 'q':
            return None
        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(txt_files):
                return os.path.join(directory, txt_files[idx - 1])
        print("Invalid choice, try again.")


def process_text(text: str, use_passive: bool, use_synonyms: bool) -> str:
    humanizer = AcademicTextHumanizer(
        p_passive=0.3,
        p_synonym_replacement=0.3,
        p_academic_transition=0.4
    )
    return humanizer.humanize_text(text, use_passive=use_passive, use_synonyms=use_synonyms)


def main():
    """Command-line interface that can process direct text or prompt for a text file."""
    # Download NLTK resources if needed
    download_nltk_resources()

    parser = argparse.ArgumentParser(description="Humanize AI Generated text")
    parser.add_argument("--text", help="The text to transform (use quotes)")
    parser.add_argument("--file", help="Path to a .txt file to read and process")
    parser.add_argument("--passive", action="store_true", help="Enable Passive Voice Transformation")
    parser.add_argument("--synonyms", action="store_true", help="Enable Synonym Replacement")

    args = parser.parse_args()

    use_passive = args.passive
    use_synonyms = args.synonyms

    input_text = None
    input_path = None

    if args.file:
        input_path = args.file
        if not os.path.isfile(input_path):
            print(f"File not found: {input_path}")
            return
        with open(input_path, 'r', encoding='utf-8') as f:
            input_text = f.read()
    elif args.text:
        input_text = args.text
    else:
        # Interactive file chooser in current working directory
        chosen = choose_file_interactive(os.getcwd())
        if not chosen:
            print("No file selected. Exiting.")
            return
        input_path = chosen
        with open(input_path, 'r', encoding='utf-8') as f:
            input_text = f.read()

    if not input_text or not input_text.strip():
        print("No text to process.")
        return

    # Process
    transformed = process_text(input_text, use_passive=use_passive, use_synonyms=use_synonyms)

    if input_path:
        # Write sibling file with suffix
        base, ext = os.path.splitext(input_path)
        out_path = f"{base}_humanized{ext}"
        with open(out_path, 'w', encoding='utf-8') as outf:
            outf.write(transformed)
        print(f"Processed file written to: {out_path}")
    else:
        print("Transformed Text:")
        print(transformed)


if __name__ == "__main__":
    main()