import sys
import os
import re
from pdf_engine import create_pdf_page, merge_pages_into_final_pdf
from pypdf import PdfReader

def parse_conversation_text(text):
    """Parses raw text into a list of conversation pairs."""
    USER_MARKER = "User"
    MODEL_MARKER = "Model"
    pairs = []
    chunks = re.split(f'\\n(?={USER_MARKER}\\n|{MODEL_MARKER}\\n)', text.strip())
    i = 0
    while i < len(chunks):
        chunk = chunks[i].strip()
        if not chunk:
            i += 1
            continue
        if chunk.startswith(USER_MARKER):
            user_text = chunk[len(USER_MARKER):].strip()
            if i + 1 < len(chunks) and chunks[i + 1].strip().startswith(MODEL_MARKER):
                model_text = chunks[i + 1].strip()[len(MODEL_MARKER):].strip()
                pairs.append({'user': user_text, 'model': model_text})
                i += 2
            else:
                pairs.append({'user': user_text, 'model': ''})
                i += 1
        elif chunk.startswith(MODEL_MARKER):
            model_text = chunk[len(MODEL_MARKER):].strip()
            pairs.append({'user': '', 'model': model_text})
            i += 1
        else:
            if i == 0 and chunk:
                 pairs.append({'user': '', 'model': chunk})
            i += 1
    return pairs

def extract_text_from_pdf(pdf_path):
    """Extracts all text from a PDF file."""
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    except Exception as e:
        print(f"Error reading PDF file: {e}")
        return None

def main():
    """Main function to run the PDF enhancer CLI."""
    print("--- PDF Conversation Enhancer ---")
    input_path = "sample_input.txt"
    output_path = "enhanced_output.pdf"
    print(f"\nStarting enhancement process...")
    print(f"Input file: {input_path}")
    print(f"Output file: {output_path}")
    with open(input_path, "r", encoding="utf-8") as f:
        raw_text = f.read()
    print("\nSuccessfully extracted text from the PDF.")
    conversation_pairs = parse_conversation_text(raw_text)
    if not conversation_pairs:
        print("Could not find any conversation pairs. Exiting.")
        return
    print(f"Found {len(conversation_pairs)} conversation pairs to process.")
    temp_pdf_paths = []
    print("\nProcessing conversation pairs and generating PDF pages...")
    for i, pair in enumerate(conversation_pairs):
        print(f"  - Processing pair {i + 1} of {len(conversation_pairs)}...")
        temp_path = f"_temp_page_{i}.pdf"
        success = create_pdf_page(
            user_text=pair['user'],
            model_text=pair['model'],
            output_path=temp_path,
            show_headings=True,
            user_heading="User",
            model_heading="Model"
        )
        if success:
            temp_pdf_paths.append(temp_path)
        else:
            print(f"Warning: Failed to create PDF page for pair {i + 1}. Skipping.")
    if not temp_pdf_paths:
        print("\nNo PDF pages were created. Exiting.")
        return
    print("\nAll pages have been generated successfully.")
    print("\nMerging pages into the final PDF...")
    merge_pages_into_final_pdf(temp_pdf_paths, output_path)
    print("\nProcess finished.")

if __name__ == "__main__":
    main()
