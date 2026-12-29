"""Public archives only. Freeze publisher IDs and the exact input hashes."""

from pathlib import Path
import os, zipfile, requests, hashlib, json

D = Path(os.environ["SCR"]) / "confluence"
D.mkdir(exist_ok=True)
here = Path(__file__).resolve().parent


def main():
    res = {}
    for name, api, num, size in [
        ("lyon", "https://zenodo.org/api/records/3877520", None, 117814816),
        (
            "rounded",
            "https://api.figshare.com/v2/articles/29632964/versions/2",
            56519009,
            4525258,
        ),
    ]:
        h = requests.get(api, timeout=40)
        h.raise_for_status()
        r = h.json()
        assert len(r["files"]) == 1
        rec = r["files"][0]
        assert rec["size"] == size
        if num is None:
            url = rec["links"]["self"]
            checksum = rec["checksum"].split(":")[-1]
            assert url.startswith("https://zenodo.org/")
            assert checksum == "68dbc4577d7db64b0c8b2b5882109060"
        else:
            assert rec["id"] == num
            url = rec["downloadUrl"] if "downloadUrl" in rec else rec["download_url"]
            checksum = rec["computed_md5"]
            assert url.startswith(
                ("https://figshare.com/", "https://ndownloader.figshare.com/")
            )
        p = D / (name + ".zip")
        if not p.exists():
            a = requests.get(url, timeout=145)
            print(name, url[:118], a.status_code, len(a.content), flush=True)
            a.raise_for_status()
            assert (
                len(a.content) == size
                and hashlib.md5(a.content).hexdigest() == checksum
            )
            p.write_bytes(a.content)
        b = p.read_bytes()
        assert len(b) == size and hashlib.md5(b).hexdigest() == checksum
        with zipfile.ZipFile(p) as folder:
            parts = {
                i.filename: i.file_size for i in folder.infolist() if not i.is_dir()
            }
        print(name, len(parts), list(parts)[:6], flush=True)
        res[name] = dict(
            doi=r.get("doi"),
            api=api,
            url=url,
            length=size,
            md5=checksum,
            sha256=hashlib.sha256(b).hexdigest(),
            members=parts,
        )
    (here / "junction-source.json").write_text(json.dumps(res, indent=2) + "\n")


if __name__ == "__main__":
    main()
