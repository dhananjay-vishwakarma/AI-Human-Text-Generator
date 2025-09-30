import argparse
import os
from transformer.app import AcademicTextHumanizer, NLP_GLOBAL, download_nltk_resources
from nltk.tokenize import word_tokenize


def choose_file_interactive(directory: str):
    """Prompt the user to enter the full absolute path to a .txt file.

    This replaces the previous behavior of listing files in the current
    directory. The function validates that the path exists, is absolute and
    ends with .txt. The user can enter 'q' to quit.
    """
    print("No --file or --text provided.")
    print("Please enter the full absolute path to a .txt file, or 'q' to quit.")
    while True:
        user_input = input("Full path: ").strip()
        if user_input.lower() == 'q':
            return None
        if not user_input:
            print("Please enter a path or 'q' to quit.")
            continue

        # Expand user (~) and environment variables
        path = os.path.expanduser(os.path.expandvars(user_input))

        if not os.path.isabs(path):
            print("Please provide an absolute path.")
            continue
        if not os.path.isfile(path):
            print(f"File not found: {path}")
            continue
        if not path.lower().endswith('.txt'):
            print("Please provide a .txt file.")
            continue

        return path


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