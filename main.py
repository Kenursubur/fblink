import requests
import time
import csv
from urllib.parse import quote

# ================== KONFIGURASI ==================
UID_LIST = [
    100000123456789,
    615512345678901,
    123456789012345,
    # tambahkan UID lain di sini
]

DELAY = 2.8          # detik
TIMEOUT = 10         # detik
OUTPUT_CSV = "facebook_uid_check.csv"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}

KEYWORDS_DISABLED = [
    "content not found",
    "this content isn't available right now",
    "this page isn't available",
    "account disabled",
    "has been disabled",
    "isn't available",
]

KEYWORDS_SUSPICIOUS = [
    "something went wrong",
    "you must log in",
    "log into facebook",
]
# ==================================================

def check_facebook_uid(uid: int) -> dict:
    url = f"https://www.facebook.com/profile.php?id={uid}"
    
    result = {
        "uid": uid,
        "link": url,
        "status": "UNKNOWN",
        "note": ""
    }
    
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=True)
        
        if r.status_code == 200:
            html = r.text.lower()
            
            # Cek redirect ke login (meskipun status 200)
            if "login" in r.url.lower() or "checkpoint" in r.url.lower():
                result["status"] = "LOGIN_REQUIRED"
                result["note"] = "Redirect ke halaman login/checkpoint"
                return result
            
            # Cek kata kunci disabled/not found
            for kw in KEYWORDS_DISABLED:
                if kw in html:
                    result["status"] = "DISABLED / NOT_FOUND"
                    result["note"] = kw
                    return result
            
            # Cek kata kunci mencurigakan
            for kw in KEYWORDS_SUSPICIOUS:
                if kw in html:
                    result["status"] = "SUSPICIOUS"
                    result["note"] = kw
                    return result
            
            # Jika lolos semua → kemungkinan besar aktif
            result["status"] = "ACTIVE"
            
        elif r.status_code == 404:
            result["status"] = "NOT_FOUND (404)"
            
        elif r.status_code in (301, 302, 303, 307, 308):
            result["status"] = "REDIRECT"
            result["note"] = f"→ {r.url}"
            
        else:
            result["status"] = f"HTTP_{r.status_code}"
            result["note"] = r.reason
            
    except requests.Timeout:
        result["status"] = "TIMEOUT"
    except requests.RequestException as e:
        result["status"] = "ERROR"
        result["note"] = str(e)[:60]
        
    return result


def main():
    print("UID".ljust(18) + " | Link".ljust(50) + " | Status")
    print("-" * 100)
    
    results = []
    
    for i, uid in enumerate(UID_LIST, 1):
        res = check_facebook_uid(uid)
        results.append(res)
        
        link_clickable = f"https://www.facebook.com/profile.php?id={uid}"
        print(f"{str(uid):<18} | {link_clickable:<50} | {res['status']}")
        if res["note"]:
            print(" " * 70 + f"└─ {res['note']}")
        
        if i < len(UID_LIST):
            time.sleep(DELAY)
    
    # Export ke CSV
    if OUTPUT_CSV:
        with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["UID", "Profile Link", "Status", "Note"])
            for r in results:
                writer.writerow([
                    r["uid"],
                    r["link"],
                    r["status"],
                    r["note"]
                ])
        print(f"\nHasil juga disimpan ke: {OUTPUT_CSV}")


if __name__ == "__main__":
    if not UID_LIST:
        print("Daftar UID masih kosong. Edit variabel UID_LIST.")
    else:
        main()