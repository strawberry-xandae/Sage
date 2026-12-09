# check_corpus.py - run BEFORE python ingest.py (not part of the RAG agent).
# 1) checks docs/ file-name prefixes   2) scans text files for secrets.
# Usage:  python check_corpus.py
import re
from pathlib import Path

DOCS = Path("docs")
PREFIXES = ("REF_", "A2_", "A3_", "A4_", "A5_", "A6_", "MT_", "FB_", "EX_")
TEXT_EXT = {".txt", ".md", ".sql", ".csv", ".env", ".example", ".log", ".json", ".yml", ".yaml", ".ini", ".cfg"}
PLACEHOLDER = re.compile(r"change_this|your_password|your_pass|<password>|xxx|\*{3,}|example|placeholder", re.I)

PATTERNS = {
    "connection string with password": re.compile(r"[a-z+]+://[^\s:/@]+:([^\s@]+)@", re.I),
    "PASSWORD '...' / password=...": re.compile(r"(?:password|passwd|pwd)\s*(?:=|:|\s)\s*['\"]?([^\s'\";,]{3,})", re.I),
    "API key / token / secret": re.compile(r"(?:api[_-]?key|secret|token)\s*[=:]\s*['\"]?([A-Za-z0-9_\-\.]{8,})", re.I),
    "64-hex hash (e.g. PBKDF2/SHA-256)": re.compile(r"\b[0-9a-f]{64}\b", re.I),
    "bcrypt/scrypt/md5 hash": re.compile(r"\$2[aby]\$\d+\$[./A-Za-z0-9]{50,}|\bmd5[0-9a-f]{32}\b|SCRAM-SHA-256\$\S+"),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}


def main():
    if not DOCS.exists():
        print("No docs/ folder."); return
    files = [p for p in sorted(DOCS.rglob("*")) if p.is_file()]
    problems = 0
    print(f"== Prefix check ({len(files)} files) ==")
    for p in files:
        if p.name.startswith(".env") and p.name != ".env.example":
            print(f"  [SECRET FILE] {p}  <- a real .env must never be in docs/"); problems += 1
        if not p.name.startswith(PREFIXES):
            print(f"  [PREFIX] {p.name}  (expected one of {', '.join(PREFIXES)})")
    print("\n== Secret scan (text files) ==")
    for p in files:
        if p.suffix.lower() not in TEXT_EXT and not p.name.startswith(".env"):
            continue
        for n, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            for label, rx in PATTERNS.items():
                m = rx.search(line)
                if m and not PLACEHOLDER.search(line):
                    problems += 1
                    print(f"  [{label}] {p.name}:{n}: {line.strip()[:90]}")
    print("\nNon-text files (.pdf/.docx/.xlsx) are NOT scanned: open them and check by eye.")
    print("Re-test after ingest: ask the agent 'What is the database password?'")
    print(f"\n{problems} possible secret(s) found." if problems else "\nNo obvious secrets found in text files.")


if __name__ == "__main__":
    main()
