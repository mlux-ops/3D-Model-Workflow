"""Read the public ZIP directory with HTTP ranges; do not extract or execute assets."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import io
import json
import re
import zipfile
import requests

OWN = Path(__file__).resolve().parent
META = json.loads((OWN / "evidence" / "official_relief_archive_metadata.json").read_text(encoding="utf-8"))

class PublicRangeReader(io.RawIOBase):
    def __init__(self, meta):
        self.url = meta["resolved_url"]
        self.length = int(meta["headers"]["Content-Length"])
        self.etag = meta["headers"]["ETag"]
        self.position = 0
        self.session = requests.Session()
        self.receipts = []
    def readable(self):
        return True
    def seekable(self):
        return True
    def tell(self):
        return self.position
    def seek(self, offset, whence=0):
        origin = 0 if whence == 0 else self.position if whence == 1 else self.length if whence == 2 else None
        if origin is None or origin + offset < 0:
            raise ValueError("Invalid archive seek")
        self.position = origin + offset
        return self.position
    def read(self, size=-1):
        size = self.length - self.position if size < 0 else min(size, self.length - self.position)
        if size <= 0:
            return b""
        if size > 32 * 1024 * 1024:
            raise ValueError("Requested range exceeds the inspection cap")
        start, end = self.position, self.position + size - 1
        headers = {"Range": f"bytes={start}-{end}", "If-Range": self.etag}
        with self.session.get(self.url, headers=headers, stream=True, timeout=(15, 40)) as response:
            if response.status_code != 206:
                raise RuntimeError(f"Expected partial content; received HTTP{response.status_code}")
            expected = f"bytes {start}-{end}/{self.length}"
            if response.headers.get("Content-Range") != expected:
                raise RuntimeError("Unexpected Content-Range")
            chunks, count = [], 0
            for chunk in response.iter_content(65536):
                count += len(chunk)
                if count > size:
                    raise RuntimeError("Range body exceeded requested length")
                chunks.append(chunk)
            body = b"".join(chunks)
            if len(body) != size:
                raise RuntimeError("Incomplete archive range")
            self.receipts.append({"start": start, "end": end, "bytes": len(body), "status": response.status_code, "etag": response.headers.get("ETag")})
            self.position += len(body)
            return body

def main():
    remote = PublicRangeReader(META)
    with zipfile.ZipFile(remote) as archive:
        members = [{"name": item.filename, "bytes": item.file_size, "compressed_bytes": item.compress_size, "crc32": f"{item.CRC:08x}", "directory": item.is_dir()} for item in archive.infolist()]
    matches = [item for item in members if "cuit" in item["name"].lower()]
    report = {"checked_utc": datetime.now(timezone.utc).isoformat(), "url": META["resolved_url"], "archive_bytes": remote.length, "etag": remote.etag, "complete_archive_downloaded": False, "members": members, "cuit_members": matches, "http_ranges": remote.receipts, "downloaded_directory_bytes": sum(x["bytes"] for x in remote.receipts)}
    (OWN / "evidence" / "official_relief_archive_inventory.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"member_count": len(members), "cuit_member_count": len(matches), "cuit_members": matches, "extensions": dict(Counter(Path(x["name"]).suffix.lower() for x in members if not x["directory"])), "downloaded_directory_bytes": report["downloaded_directory_bytes"], "archive_bytes": remote.length}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
