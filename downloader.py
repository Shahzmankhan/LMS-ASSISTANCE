import os
import re

def download_course_pdfs(pdfs_data, session):
    for course, pdfs in pdfs_data.items():
        # Sanitize course name for folder name
        folder = re.sub(r'[<>:"/\\|?*]', '_', course)
        os.makedirs(folder, exist_ok=True)

        for pdf in pdfs:
            url = pdf['url']
            name = pdf['name']
            if not name.lower().endswith('.pdf'):
                name += '.pdf'
            # Sanitize filename
            name = re.sub(r'[<>:"/\\|?*]', '_', name)
            filepath = os.path.join(folder, name)

            try:
                print(f"Downloading {name} to {folder}")
                resp = session.get(url, timeout=15)
                resp.raise_for_status()
                with open(filepath, 'wb') as f:
                    f.write(resp.content)
                print(f"  [OK] Downloaded {name}")
            except Exception as e:
                print(f"  [ERROR] Downloading {name}: {e}")


def download_course_files(files_data, session):
    total_files = sum(len(files) for files in files_data.values())
    print(f"Starting download of {total_files} files across {len(files_data)} courses")
    
    for course, files in files_data.items():
        # Sanitize course name for folder name
        folder = re.sub(r'[<>:"/\\|?*]', '_', course)
        os.makedirs(folder, exist_ok=True)
        print(f"Created/using folder: {folder} for course {course}")

        for file in files:
            url = file['url']
            name = file['name']
            # Try to get extension from url if name doesn't have one
            if '.' not in name:
                url_parts = url.split('/')
                if url_parts:
                    last_part = url_parts[-1]
                    if '.' in last_part:
                        name = last_part.split('?')[0]  # remove query params
            # Sanitize filename
            name = re.sub(r'[<>:"/\\|?*]', '_', name)
            filepath = os.path.join(folder, name)

            print(f"  Attempting to download: {name} from {url}")
            if os.path.exists(filepath):
                print(f"    [SKIP] File already exists: {filepath}")
                continue
            try:
                resp = session.get(url, timeout=15)
                resp.raise_for_status()
                with open(filepath, 'wb') as f:
                    f.write(resp.content)
                print(f"    [OK] Downloaded {name} ({len(resp.content)} bytes)")
            except Exception as e:
                print(f"    [ERROR] Downloading {name}: {e}")