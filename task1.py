import os
import re
import pymupdf
import tiktoken


def clean_text(text):
    header_words = ["resume", "curriculum vitae"]
    clean_lines = []

    for line in text.split("\n"):
        words = line.split()
        line = " ".join(words)

        if line == "":
            continue

        if line.lower() in header_words:
            continue

        if re.fullmatch(r"page \d+ of \d+", line.lower()):
            continue

        clean_lines.append(line)

    return "\n".join(clean_lines)


def read_resume(path):
    text = ""

    if path.endswith(".pdf"):
        document = pymupdf.open(path)
        for page in document:
            page_text = page.get_text()
            text = text + page_text + "\n"
        document.close()
    elif path.endswith(".txt"):
        file = open(path, "r", encoding="utf-8")
        text = file.read()
        file.close()
    else:
        raise ValueError("only PDF and text files are allowed")

    text = clean_text(text)

    if text == "":
        if path.endswith(".pdf"):
            raise ValueError("no text found (scanned file)")
        else:
            raise ValueError("the file is empty")

    return text


def count_tokens(text):
    encoding = tiktoken.get_encoding("o200k_base")
    tokens = encoding.encode(text)
    return len(tokens)


if __name__ == "__main__":
    folder = "resumes"
    file_names = os.listdir(folder)
    file_names.sort()

    for file_name in file_names:
        path = os.path.join(folder, file_name)

        try:
            text = read_resume(path)
            characters = len(text)
            tokens = count_tokens(text)
            print(f"{file_name}: {characters} characters, {tokens} tokens")
        except Exception as error:
            print(f"{file_name}: Error - {error}")