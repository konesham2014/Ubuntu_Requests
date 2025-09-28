import requests
import os
import hashlib
from urllib.parse import urlparse

# A small helper to create safe filenames
def make_filename(url, content_type):
    parsed_url = urlparse(url)
    base = os.path.basename(parsed_url.path)

    # If nothing useful, fall back to a hash
    if not base or "." not in base:
        ext = content_type.split("/")[-1] if "/" in content_type else "jpg"
        base = f"image_{hashlib.md5(url.encode()).hexdigest()}.{ext}"
    return base

def fetch_image(url, save_dir="Fetched_Images", max_size_mb=10):
    try:
        os.makedirs(save_dir, exist_ok=True)

        # Stream download so we can check size
        with requests.get(url, stream=True, timeout=10) as response:
            response.raise_for_status()

            content_type = response.headers.get("Content-Type", "")
            if not content_type.startswith("image/"):
                print(f"✗ Skipped (not an image): {url}")
                return

            filename = make_filename(url, content_type)
            filepath = os.path.join(save_dir, filename)

            # Skip if already exists
            if os.path.exists(filepath):
                print(f"⚠ Skipped (already exists): {filename}")
                return

            # Check file size if provided in headers
            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > max_size_mb * 1024 * 1024:
                print(f"✗ Skipped (too large > {max_size_mb}MB): {url}")
                return

            # Write in chunks, ensuring we don't exceed size limit
            downloaded = 0
            with open(filepath, "wb") as f:
                for chunk in response.iter_content(1024 * 8):
                    if chunk:
                        downloaded += len(chunk)
                        if downloaded > max_size_mb * 1024 * 1024:
                            print(f"✗ Stopped (file grew too large > {max_size_mb}MB): {filename}")
                            f.close()
                            os.remove(filepath)
                            return
                        f.write(chunk)

            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")

    except requests.exceptions.Timeout:
        print(f"✗ Connection timed out while fetching: {url}")
    except requests.exceptions.HTTPError as e:
        print(f"✗ HTTP error for {url}: {e}")
    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error for {url}: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")

def main():
    print("🌍 Welcome to the Ubuntu Image Fetcher")
    print("A mindful tool for gathering and sharing images with care\n")

    raw_input = input("Please enter one or more image URLs (separate with commas): ")
    urls = [u.strip() for u in raw_input.split(",") if u.strip()]

    if not urls:
        print("✗ No URLs provided. Please try again with at least one image link.")
        return

    for url in urls:
        fetch_image(url)

    print("\n🤝 Connection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
