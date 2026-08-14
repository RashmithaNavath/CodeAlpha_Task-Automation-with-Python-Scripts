"""
Real-Life Task Automation Console Application
===============================================================================
A modular Python console tool implementing three essential automations:

1. Option 1: Move all .jpg/.jpeg files from source to destination (os & shutil)
2. Option 2: Extract all email addresses from a text file (re & file handling)
3. Option 3: Scrape the HTML <title> of a webpage and save to file (requests)
===============================================================================
"""

import os
import re
import shutil
import html
from datetime import datetime

# Requests import with graceful fallback
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    requests = None
    REQUESTS_AVAILABLE = False
    import urllib.request
    import urllib.error


# =============================================================================
# OPTION 1: JPG FILE MOVER (os & shutil)
# =============================================================================

def move_jpg_files(source_dir: str, dest_dir: str) -> dict:
    """
    Moves all .jpg and .jpeg files from source_dir to dest_dir.

    Args:
        source_dir (str): Path to the source folder.
        dest_dir (str): Path to the destination folder.

    Returns:
        dict: Summary containing count of moved files, list of filenames, and paths.
    """
    source_path = os.path.abspath(os.path.expanduser(source_dir.strip().strip('"').strip("'")))
    dest_path = os.path.abspath(os.path.expanduser(dest_dir.strip().strip('"').strip("'")))

    # 1. Validation: Check if source folder exists and is a directory
    if not os.path.exists(source_path):
        raise FileNotFoundError(f"Source folder does not exist: '{source_path}'")
    if not os.path.isdir(source_path):
        raise NotADirectoryError(f"Source path is not a directory: '{source_path}'")

    if source_path == dest_path:
        raise ValueError("Source folder and destination folder cannot be the same.")

    # 2. Ensure destination folder exists (creates parent directories if needed)
    os.makedirs(dest_path, exist_ok=True)

    # 3. Discover all .jpg / .jpeg files (case-insensitive)
    valid_extensions = (".jpg", ".jpeg")
    all_files = os.listdir(source_path)
    jpg_files = [
        f for f in all_files 
        if f.lower().endswith(valid_extensions) and os.path.isfile(os.path.join(source_path, f))
    ]

    if not jpg_files:
        return {
            "source_dir": source_path,
            "dest_dir": dest_path,
            "moved_count": 0,
            "files": [],
            "message": f"No .jpg/.jpeg files found in '{source_path}'."
        }

    # 4. Move files to destination folder using shutil.move
    moved_files = []
    for filename in jpg_files:
        src_file = os.path.join(source_path, filename)
        dest_file = os.path.join(dest_path, filename)

        # Handle filename collisions in destination folder
        if os.path.exists(dest_file):
            base, ext = os.path.splitext(filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_filename = f"{base}_{timestamp}{ext}"
            dest_file = os.path.join(dest_path, new_filename)
            filename = new_filename

        shutil.move(src_file, dest_file)
        moved_files.append(filename)

    return {
        "source_dir": source_path,
        "dest_dir": dest_path,
        "moved_count": len(moved_files),
        "files": moved_files,
        "message": f"Successfully moved {len(moved_files)} .jpg/.jpeg file(s)."
    }


def run_jpg_mover_cli():
    """CLI workflow for moving JPG files."""
    print("\n" + "=" * 65)
    print("📁 TASK 1: MOVE .JPG FILES (os & shutil)")
    print("=" * 65)
    print("This task organizes and transfers all .jpg/.jpeg images into a destination folder.\n")

    source = input("👉 Enter source folder path: ").strip()
    if not source:
        print("❌ Error: Source folder path cannot be empty.")
        return

    destination = input("👉 Enter destination folder path: ").strip()
    if not destination:
        print("❌ Error: Destination folder path cannot be empty.")
        return

    try:
        result = move_jpg_files(source, destination)
        print("\n" + "-" * 65)
        print("📊 EXECUTION SUMMARY")
        print("-" * 65)
        print(f"Source Folder     : {result['source_dir']}")
        print(f"Destination Folder: {result['dest_dir']}")
        print(f"Files Moved       : {result['moved_count']}")
        if result['files']:
            print("\nMoved Files List:")
            for idx, fname in enumerate(result['files'], 1):
                print(f"  {idx}. {fname}")
        else:
            print(f"\nℹ️  {result['message']}")
        print("-" * 65)
    except Exception as e:
        print(f"\n❌ Error during file move: {e}")


# =============================================================================
# OPTION 2: EMAIL ADDRESS EXTRACTOR (re & file handling)
# =============================================================================

# Comprehensive regex pattern for standard email addresses
EMAIL_REGEX = re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+')


def extract_emails_from_text(text: str) -> list:
    """Extracts unique email addresses from a string."""
    matches = EMAIL_REGEX.findall(text)
    seen = set()
    unique_emails = []
    for email in matches:
        clean_email = email.rstrip(".")
        normalized = clean_email.lower()
        if normalized not in seen:
            seen.add(normalized)
            unique_emails.append(clean_email)
    return unique_emails


def extract_emails_from_file(input_filepath: str, output_filepath: str = "extracted_emails.txt") -> dict:
    """
    Reads an input text file, extracts all email addresses using regex,
    and writes them to an output file.
    """
    src_path = os.path.abspath(os.path.expanduser(input_filepath.strip().strip('"').strip("'")))
    out_path = os.path.abspath(os.path.expanduser(output_filepath.strip().strip('"').strip("'")))

    # 1. Validation: Check if input file exists
    if not os.path.exists(src_path):
        raise FileNotFoundError(f"Input file not found: '{src_path}'")
    if not os.path.isfile(src_path):
        raise ValueError(f"Specified path is a directory, not a file: '{src_path}'")

    # 2. Read file content
    try:
        with open(src_path, "r", encoding="utf-8") as f:
            content = f.read()
    except UnicodeDecodeError:
        with open(src_path, "r", encoding="latin-1") as f:
            content = f.read()

    # 3. Extract emails using regex
    emails = extract_emails_from_text(content)

    if not emails:
        return {
            "input_file": src_path,
            "output_file": out_path,
            "total_found": 0,
            "emails": [],
            "message": f"No email addresses were found in '{src_path}'."
        }

    # 4. Save to destination file using standard file handling
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# Extracted Email Addresses Report\n")
        f.write(f"# Source File: {src_path}\n")
        f.write(f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"# Total Unique Emails: {len(emails)}\n\n")
        for email in emails:
            f.write(f"{email}\n")

    return {
        "input_file": src_path,
        "output_file": out_path,
        "total_found": len(emails),
        "emails": emails,
        "message": f"Successfully extracted and saved {len(emails)} email address(es)."
    }


def run_email_extractor_cli():
    """CLI workflow for extracting email addresses."""
    print("\n" + "=" * 65)
    print("📧 TASK 2: EXTRACT EMAIL ADDRESSES (re & file handling)")
    print("=" * 65)
    print("This task extracts all email addresses from a text file and saves them to a file.\n")

    input_file = input("👉 Enter source .txt file path: ").strip()
    if not input_file:
        print("❌ Error: Input file path cannot be empty.")
        return

    output_file = input("👉 Enter output file path (Press Enter for 'extracted_emails.txt'): ").strip()
    if not output_file:
        output_file = "extracted_emails.txt"

    try:
        result = extract_emails_from_file(input_file, output_file)
        print("\n" + "-" * 65)
        print("📊 EXECUTION SUMMARY")
        print("-" * 65)
        print(f"Source File     : {result['input_file']}")
        print(f"Output File     : {result['output_file']}")
        print(f"Emails Extracted: {result['total_found']}")
        if result['emails']:
            print("\nExtracted Emails:")
            for idx, email in enumerate(result['emails'], 1):
                print(f"  {idx}. {email}")
            print(f"\n✅ All emails written to: {result['output_file']}")
        else:
            print(f"\nℹ️  {result['message']}")
        print("-" * 65)
    except Exception as e:
        print(f"\n❌ Error during email extraction: {e}")


# =============================================================================
# OPTION 3: WEBPAGE TITLE SCRAPER (requests & HTML parsing)
# =============================================================================

def parse_html_title(html_content: str) -> str:
    """Extracts and cleans the text inside <title>...</title> tags."""
    match = re.search(r'<title[^>]*>(.*?)</title>', html_content, re.IGNORECASE | re.DOTALL)
    if match:
        raw_title = match.group(1).strip()
        clean_title = re.sub(r'\s+', ' ', raw_title)
        return html.unescape(clean_title)
    return ""


def scrape_webpage_title(url: str, output_filepath: str = "scraped_titles.txt") -> dict:
    """
    Fetches the webpage at the given URL, extracts its HTML <title>,
    and appends/saves it to a file.
    """
    target_url = url.strip()
    if not (target_url.startswith("http://") or target_url.startswith("https://")):
        target_url = "https://" + target_url

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko)"
    }

    if REQUESTS_AVAILABLE:
        try:
            response = requests.get(target_url, headers=headers, timeout=10)
            response.raise_for_status()
            html_text = response.text
            status_code = response.status_code
        except requests.exceptions.MissingSchema:
            raise ValueError(f"Invalid URL format: '{url}'")
        except requests.exceptions.ConnectionError:
            raise ConnectionError(f"Could not connect to '{target_url}'. Please check the URL or your network.")
        except requests.exceptions.Timeout:
            raise TimeoutError(f"Request to '{target_url}' timed out after 10 seconds.")
        except requests.exceptions.HTTPError as e:
            raise RuntimeError(f"HTTP Error {response.status_code}: {e}")
    else:
        try:
            req = urllib.request.Request(target_url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as resp:
                status_code = resp.status
                html_text = resp.read().decode("utf-8", errors="replace")
        except Exception as e:
            raise RuntimeError(f"Failed to fetch '{target_url}': {e}")

    title = parse_html_title(html_text) or "[No <title> tag found in HTML]"

    out_path = os.path.abspath(os.path.expanduser(output_filepath.strip().strip('"').strip("'")))
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(out_path, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] URL: {target_url}\n")
        f.write(f"Title: {title}\n")
        f.write("-" * 60 + "\n")

    return {
        "url": target_url,
        "status_code": status_code,
        "title": title,
        "output_file": out_path,
        "timestamp": timestamp
    }


def run_webpage_scraper_cli():
    """CLI workflow for scraping webpage titles."""
    print("\n" + "=" * 65)
    print("🌐 TASK 3: SCRAPE WEBPAGE TITLE (requests & HTML parsing)")
    print("=" * 65)
    print("This task fetches a webpage URL, extracts the <title> tag, and saves it to a file.\n")

    url = input("👉 Enter webpage URL (e.g., https://example.com): ").strip()
    if not url:
        print("❌ Error: URL cannot be empty.")
        return

    output_file = input("👉 Enter output file path (Press Enter for 'scraped_titles.txt'): ").strip()
    if not output_file:
        output_file = "scraped_titles.txt"

    try:
        print(f"⏳ Connecting and fetching title from: {url} ...")
        result = scrape_webpage_title(url, output_file)
        print("\n" + "-" * 65)
        print("📊 EXECUTION SUMMARY")
        print("-" * 65)
        print(f"Target URL   : {result['url']}")
        print(f"HTTP Status  : {result['status_code']}")
        print(f"Scraped Title: \"{result['title']}\"")
        print(f"Saved To     : {result['output_file']}")
        print("-" * 65)
        print(f"✅ Successfully appended title to '{result['output_file']}'.")
    except Exception as e:
        print(f"\n❌ Error during web scraping: {e}")


# =============================================================================
# MAIN INTERACTIVE MENU
# =============================================================================

def display_menu():
    """Prints the main interactive automation selection menu."""
    print("\n" + "=" * 65)
    print("          ⚡ REAL-LIFE TASK AUTOMATION TOOLKIT ⚡            ")
    print("=" * 65)
    print("Select an automation task to run:")
    print("  1. 📁 Move all .jpg files from a folder to a new destination (os & shutil)")
    print("  2. 📧 Extract all email addresses from a .txt file (re & file handling)")
    print("  3. 🌐 Scrape the title of a webpage and save to a file (requests)")
    print("  4. 🚪 Exit")
    print("=" * 65)


def main():
    """Main entry point loop for the automation console application."""
    print("Welcome to the Task Automation Toolkit!")
    while True:
        display_menu()
        choice = input("Enter your choice (1-4): ").strip()

        if choice == "1":
            run_jpg_mover_cli()
        elif choice == "2":
            run_email_extractor_cli()
        elif choice == "3":
            run_webpage_scraper_cli()
        elif choice == "4" or choice.lower() in ("exit", "quit", "q"):
            print("\n👋 Exiting Automation Toolkit. Have a productive day!\n")
            break
        else:
            print("⚠️  Invalid selection. Please choose an option from 1 to 4.")


if __name__ == "__main__":
    main()