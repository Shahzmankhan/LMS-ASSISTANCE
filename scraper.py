# scraper.py
"""Scrape Moodle LMS assignments using requests + BeautifulSoup.

This avoids running a browser and is more stable in headless environments.
"""

import json
import re
from urllib.parse import urljoin

import config
from bs4 import BeautifulSoup
import time


def _clean_text(text: str) -> str:
    if not text:
        return ""
    return " ".join(text.strip().split())


def _find_course_links(html: str, base_url: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    courses = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if "course/view.php?id=" in href:
            url = urljoin(base_url, href)
            name = _clean_text(a.text) or "Unnamed Course"
            courses.append({"name": name, "url": url})
    return courses


def _find_activity_links(html: str, base_url: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith("#") or href.lower().startswith("javascript:"):
            continue

        full_url = urljoin(base_url, href)

        if "/mod/assign/" in href or "/mod/quiz/" in href or "/mod/forum/" in href:
            links.append({"name": _clean_text(a.text) or "Unnamed Activity", "url": full_url})
    return links


def _find_pdf_links(html: str, base_url: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    pdfs = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith("#") or href.lower().startswith("javascript:"):
            continue

        full_url = urljoin(base_url, href)

        if href.lower().endswith('.pdf') or 'pdf' in href.lower():
            name = _clean_text(a.text) or href.split('/')[-1] or "Unnamed PDF"
            pdfs.append({"name": name, "url": full_url})
    return pdfs


def _find_file_links(html: str, base_url: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    files = []
    file_extensions = ['.pdf', '.ppt', '.pptx']  # Only PDFs and PowerPoint slides
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith("#") or href.lower().startswith("javascript:"):
            continue

        full_url = urljoin(base_url, href)

        # Skip assignment, quiz, forum links
        if "/mod/assign/" in href or "/mod/quiz/" in href or "/mod/forum/" in href:
            continue

        # Check if it's a PDF or PPT link
        if any(href.lower().endswith(ext) for ext in file_extensions) or ('/pluginfile.php' in href.lower() and any(ext in href.lower() for ext in file_extensions)):
            name = _clean_text(a.text) or href.split('/')[-1] or "Unnamed File"
            files.append({"name": name, "url": full_url})
    return files


def _find_resource_links(html: str, base_url: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    resources = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if "/mod/resource/" in href:
            full_url = urljoin(base_url, href)
            name = _clean_text(a.text) or "Unnamed Resource"
            resources.append({"name": name, "url": full_url})
    return resources


def _extract_download_link(html: str, base_url: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    print("        All <a> links on page:")
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        text = _clean_text(a.text).lower()
        print(f"          {href} (text: '{text}')")
        if '/pluginfile.php' in href.lower() or href.lower().endswith(('.pdf', '.ppt', '.pptx')) or 'download' in text:
            full_url = urljoin(base_url, href)
            print(f"        Found download link: {full_url}")
            return full_url
    
    print("        All <embed>, <object>, and <iframe> tags:")
    for tag in soup.find_all(['embed', 'object', 'iframe']):
        src = tag.get('src') or tag.get('data')
        if src:
            print(f"          {src}")
            if '/pluginfile.php' in src.lower() or src.lower().endswith(('.pdf', '.ppt', '.pptx')):
                full_url = urljoin(base_url, src)
                print(f"        Found embedded file: {full_url}")
                return full_url
    
    print("        No download link found")
    return None


def _extract_due_date(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    # Moodle assignment pages typically include a submission status table with a "Due date" row.
    # Try to locate the table row and return the cell text.
    for th in soup.find_all("th"):
        if th.text and "due date" in th.text.lower():
            td = th.find_next_sibling("td")
            if td and td.text.strip():
                return _clean_text(td.text)

    # Fallback: look for common selectors or patterns.
    selectors = [".submissionduedate", ".submissiondue", ".dates", ".date", "[data-duedate]", "#due-date", "[id*='due']"]
    for sel in selectors:
        el = soup.select_one(sel)
        if el and el.text.strip():
            return _clean_text(el.text)

    body = soup.get_text(separator="\n")
    for line in body.splitlines():
        low = line.lower().strip()
        if "due" in low and any(m in low for m in ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]):
            if len(low) > 10:
                return _clean_text(line)

    return "No due date found"


def _extract_submission_status(html: str) -> tuple[str, bool | None]:
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(separator="\n").lower()

    if "not submitted" in text or "not yet submitted" in text or "no submission" in text:
        return "Not submitted", False
    if "submitted for" in text or "submitted" in text:
        if "not submitted" not in text:
            return "Submitted", True
    return "Unknown", None


def _extract_instructions(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    selectors = [".box.generalbox", ".content", ".instructions", ".description"]
    for sel in selectors:
        el = soup.select_one(sel)
        if el and el.text.strip():
            return _clean_text(el.text)

    for p in soup.find_all("p"):
        t = _clean_text(p.text)
        if len(t) > 50:
            return t

    return "No instructions"


def get_assignments(session):
    assignments_data = []

    print("Looking for course links...")
    dashboard_resp = session.get(config.DASHBOARD_URL, timeout=15)
    dashboard_resp.raise_for_status()

    course_list = _find_course_links(dashboard_resp.text, config.LMS_URL)
    print(f"Found {len(course_list)} courses")

    for course in course_list:
        course_name = course.get("name") or "Unknown"
        course_url = course.get("url")
        try:
            print(f"Opening course: {course_name}")
            course_resp = session.get(course_url, timeout=15)
            course_resp.raise_for_status()

            soup = BeautifulSoup(course_resp.text, "html.parser")
            if soup.title and "Course:" in soup.title.text:
                course_name = soup.title.text.split("Course:")[-1].strip()
                print(f"  [Using title] {course_name}")

            activity_links = _find_activity_links(course_resp.text, course_url)
            if not activity_links:
                print("  No activities/assignments in this course (may not have any)")
                continue

            print(f"  Found {len(activity_links)} activity link(s)")

            for activity in activity_links:
                assignment_name = activity.get("name")
                assignment_url = activity.get("url")

                print(f"    Checking: {assignment_name}")
                asg_resp = session.get(assignment_url, timeout=15)
                asg_resp.raise_for_status()

                due_date = _extract_due_date(asg_resp.text)
                status_text, submitted = _extract_submission_status(asg_resp.text)
                instructions = _extract_instructions(asg_resp.text)

                assignments_data.append({
                    "course": course_name,
                    "assignment": assignment_name,
                    "due_date": due_date,
                    "submission_status": status_text,
                    "submitted": submitted,
                    "instructions": instructions[:500],
                    "url": assignment_url,
                })

        except Exception as e:
            print(f"  Error with course '{course_name}': {e}")
            continue

    try:
        with open("assignments.json", "w", encoding="utf-8") as f:
            json.dump(assignments_data, f, indent=4, ensure_ascii=False)
        print(f"\n[OK] Saved {len(assignments_data)} assignments to assignments.json")
        print(f"[DEBUG] Returning {len(assignments_data)} assignments from get_assignments")
    except Exception as e:
        print(f"Error saving to JSON: {e}")

    return assignments_data


def get_course_pdfs(session):
    pdfs_data = {}

    print("Looking for course links for PDFs...")
    dashboard_resp = session.get(config.DASHBOARD_URL, timeout=15)
    dashboard_resp.raise_for_status()

    course_list = _find_course_links(dashboard_resp.text, config.LMS_URL)
    print(f"Found {len(course_list)} courses for PDFs")

    for course in course_list:
        course_name = course.get("name") or "Unknown"
        course_url = course.get("url")
        try:
            print(f"Opening course for PDFs: {course_name}")
            course_resp = session.get(course_url, timeout=15)
            course_resp.raise_for_status()

            soup = BeautifulSoup(course_resp.text, "html.parser")
            if soup.title and "Course:" in soup.title.text:
                course_name = soup.title.text.split("Course:")[-1].strip()
                print(f"  [Using title] {course_name}")

            pdf_links = _find_pdf_links(course_resp.text, course_url)
            if not pdf_links:
                print("  No PDFs in this course")
                continue

            print(f"  Found {len(pdf_links)} PDF(s)")
            pdfs_data[course_name] = pdf_links

        except Exception as e:
            print(f"  Error with course '{course_name}': {e}")
            continue

    try:
        with open("course_pdfs.json", "w", encoding="utf-8") as f:
            json.dump(pdfs_data, f, indent=4, ensure_ascii=False)
        print(f"\n[OK] Saved PDFs for {len(pdfs_data)} courses to course_pdfs.json")
    except Exception as e:
        print(f"Error saving PDFs to JSON: {e}")

    return pdfs_data


def get_course_files(session):
    files_data = {}

    print("Looking for course links for files...")
    dashboard_resp = session.get(config.DASHBOARD_URL, timeout=15)
    dashboard_resp.raise_for_status()

    course_list = _find_course_links(dashboard_resp.text, config.LMS_URL)
    print(f"Found {len(course_list)} courses for files")

    for course in course_list:
        course_name = course.get("name") or "Unknown"
        course_url = course.get("url")
        try:
            print(f"Opening course for files: {course_name}")
            course_resp = session.get(course_url, timeout=15)
            course_resp.raise_for_status()

            soup = BeautifulSoup(course_resp.text, "html.parser")
            if soup.title and "Course:" in soup.title.text:
                course_name = soup.title.text.split("Course:")[-1].strip()
                print(f"  [Using title] {course_name}")

            # Find direct file links
            file_links = _find_file_links(course_resp.text, course_url)
            print(f"    Found {len(file_links)} direct file links")
            
            # Find resource links and visit them to get download links
            resource_links = _find_resource_links(course_resp.text, course_url)
            print(f"    Found {len(resource_links)} resource links")
            for resource in resource_links:
                print(f"      Visiting resource: {resource['name']} at {resource['url']}")
                try:
                    res_resp = session.get(resource['url'], timeout=15)
                    res_resp.raise_for_status()
                    print(f"        Final URL after redirects: {res_resp.url}")
                    # Check if the response is redirected to a file
                    if '/pluginfile.php' in res_resp.url or res_resp.url.lower().endswith(('.pdf', '.ppt', '.pptx')):
                        print(f"        Resource redirects to file: {res_resp.url}")
                        file_links.append({"name": resource['name'], "url": res_resp.url})
                        continue
                    # Otherwise, parse the HTML
                    download_url = _extract_download_link(res_resp.text, resource['url'])
                    if download_url:
                        print(f"        Found download URL: {download_url}")
                        file_links.append({"name": resource['name'], "url": download_url})
                    else:
                        print(f"        No download URL found for {resource['name']}")
                except Exception as e:
                    print(f"        Error accessing resource {resource['name']}: {e}")
                    continue
                time.sleep(1)  # Delay to avoid rate limiting

            if not file_links:
                print("  No files in this course")
                continue

            print(f"  Found {len(file_links)} file(s)")
            files_data[course_name] = file_links

        except Exception as e:
            print(f"  Error with course '{course_name}': {e}")
            continue

    try:
        with open("course_files.json", "w", encoding="utf-8") as f:
            json.dump(files_data, f, indent=4, ensure_ascii=False)
        print(f"\n[OK] Saved files for {len(files_data)} courses to course_files.json")
    except Exception as e:
        print(f"Error saving files to JSON: {e}")

    return files_data
