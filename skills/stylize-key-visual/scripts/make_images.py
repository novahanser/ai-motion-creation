#!/usr/bin/env python3
"""Validate an image batch locally. Only --send enables network requests.

Use JSON rows containing name, to, prompt, and optionally model, size, quality,
transparent and images. For edits, --own-dir must contain only approved PNGs.
The job file, output paths, local names and API key never enter a request body.
The image service receives the prompt, options, approved pixels and a separate
authorization header. Do not put private text or personal imagery in the inputs.
"""
import argparse
import base64
import io
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import time
from PIL import Image

def clean_png(blob):
    # Copy the encoded pixels verbatim. Omit text, EXIF, timestamps, profiles
    # with embedded descriptions and unknown private chunks.
    signature = b"\x89PNG\r\n\x1a\n"
    if not blob.startswith(signature):
        raise ValueError("expected a PNG")
    with Image.open(io.BytesIO(blob)) as im:
        if getattr(im, "is_animated", False):
            raise ValueError("use a still PNG")
        im.verify()
    result = bytearray(signature)
    i = len(signature)
    keep = {b"IHDR", b"PLTE", b"tRNS", b"sRGB", b"gAMA", b"cHRM", b"IDAT", b"IEND"}
    while i+12 <= len(blob):
        end = i + 12 + int.from_bytes(blob[i:i+4], "big")
        tag = blob[i+4:i+8]
        if end > len(blob):
            break
        if tag in keep:
            result.extend(blob[i:end])
        if tag == b"IEND":
            return bytes(result)
        i = end
    raise ValueError("incomplete PNG")

def prepare(job, a):
    name = job["name"]
    if not isinstance(name, str) or not name.strip() or name in {".", ".."} or any(c in name for c in "/\\:"):
        raise ValueError("invalid job name")
    dest = Path(job["to"]) / (name + ".png")
    model = job.get("model") or a.model
    prompt = job["prompt"]
    if not isinstance(model, str) or not model.strip() or not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("supply a model and prompt")
    images = job.get("images", [])
    if not isinstance(images, list) or (images and not a.own_dir):
        raise ValueError("edits require an explicit image directory")
    inputs = []
    for filename in images:
        path = Path(filename).resolve(strict=True)
        if a.own_dir.resolve(strict=True) not in path.parents or not path.is_file() or path.suffix.lower() != ".png":
            raise ValueError("unapproved input")
        clean_png(path.read_bytes())
        inputs.append(path)
    body = dict(model=model, prompt=prompt, size=job.get("size","1536x1024"),
                quality=job.get("quality","high"), output_format="png", n=1)
    if job.get("transparent"):
        body["background"] = "transparent"
    return dest, body, inputs

def one(task, a, key):
    dest, body, inputs = task
    if dest.exists():
        return "skipped"
    import requests
    data = []
    for i, path in enumerate(inputs):
        if a.own_dir.resolve(strict=True) not in path.resolve(strict=True).parents:
            raise ValueError("unapproved input")
        data.append(("image[]", ("input%d.png" % i, clean_png(path.read_bytes()), "image/png")))
    endpoint = "https://api.openai.com/v1/images/" + ("edits" if data else "generations")
    options = dict(data={k: str(v) for k, v in body.items()}, files=data) if data else dict(json=body)
    for i in range(a.retries + 1):
        try:
            r = requests.post(endpoint, headers={"Authorization":"Bearer " + key},
                              timeout=a.timeout, allow_redirects=False, **options)
            if r.status_code == 200:
                raw = base64.b64decode(r.json()["data"][0]["b64_json"], validate=True)
                blob = clean_png(raw)
                dest.parent.mkdir(exist_ok=True, parents=True)
                with dest.open("xb") as f:
                    f.write(blob)
                return "saved"
            if r.status_code not in (408, 409, 429, 500, 502, 503, 504) or i == a.retries:
                return "failed (HTTP %d)" % r.status_code
        except requests.RequestException:
            if i == a.retries:
                return "failed (network)"
        time.sleep(min(60, 10 * (i+1)))
    return "failed"

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("jobs",type=Path)
    ap.add_argument("--parallel", type=int, default=4)
    ap.add_argument("--only", default="")
    ap.add_argument("--model", default="")
    ap.add_argument("--key-file", type=Path)
    ap.add_argument("--own-dir", type=Path)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--send", action="store_true", help="send validated jobs to the image service")
    a = ap.parse_args()
    if a.parallel < 1 or a.retries < 0 or a.timeout < 1:
        ap.error("invalid limits")
    only = set(filter(None, a.only.split(",")))
    try:
        jobs = json.loads(a.jobs.read_text(encoding="utf-8-sig"))
        if not isinstance(jobs, list):
            raise ValueError
        tasks = [prepare(row, a) for row in jobs if not only or row["name"] in only]
        if not tasks or len({t[0].resolve() for t in tasks}) != len(tasks):
            raise ValueError
    except Exception:
        ap.error("check the batch, required fields, model, unique outputs and approved PNG inputs")
    print("Validated",len(tasks),"jobs with",sum(len(t[2]) for t in tasks),"images")
    if not a.send:
        print("Local validation only. No request sent.")
        return 0
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key and a.key_file:
        try:
            key = a.key_file.read_text(encoding="utf-8").strip()
        except (OSError, UnicodeError):
            ap.error("cannot read the key file")
    if not key:
        ap.error("set OPENAI_API_KEY or supply --key-file")
    failed = False
    with ThreadPoolExecutor(a.parallel) as pool:
        futures = [pool.submit(one, t, a, key) for t in tasks]
        for i, f in enumerate(futures, 1):
            try:
                status = f.result()
            except Exception:
                status = "failed (request, image or file error)"
            failed |= status.startswith("failed")
            print("Job",i,status,flush=True)
    return int(failed)

if __name__ == "__main__":
    raise SystemExit(main())
