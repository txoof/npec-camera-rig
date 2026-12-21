"""#715, metrology log 65.18. Read-only scan of a block device for Fiji/ImageJ ROI data at the start of 4 KiB blocks.

Finds (1) single .roi files: blocks starting with b"Iout"; (2) zip archives whose first entry
is a .roi (RoiSet zips): blocks starting with b"PK\\x03\\x04" and an entry name ending in .roi.
Each hit is copied (64 KiB for a .roi, 16 MiB for a zip) into OUT, named by its byte offset.
The device is opened read-only; nothing is written to it. Usage:
    sudo python3 scan_roi.py /dev/sdc1 /var/tmp/npec-recovery/roi-scan
Run on 2026-12-20 10:33 to 11:55 local time on media-server: 634 .roi files and 6,644 ROI zips. The output folder
must be on another disk than the one scanned.
"""
import os, sys, time, struct

dev, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
BLOCK, CHUNK = 4096, 256 * 1024 * 1024
OVERLAP = 16 * 1024 * 1024  # enough to copy a hit near a chunk end
log = open(os.path.join(out, "scan.log"), "a", buffering=1)
fd = os.open(dev, os.O_RDONLY)
size = os.lseek(fd, 0, os.SEEK_END)
t0, pos, hits = time.time(), 0, 0
log.write(f"start {time.strftime('%F %T')} {dev} {size} bytes\n")


def save(off, n, kind):
    global hits
    data = os.pread(fd, n, off)
    with open(os.path.join(out, f"{kind}_{off:014d}.{'roi' if kind == 'roi' else 'zip'}"), "wb") as f:
        f.write(data)
    hits += 1


while pos < size:
    buf = os.pread(fd, CHUNK, pos)
    if not buf:
        break
    for sig, kind in ((b"Iout", "roi"), (b"PK\x03\x04", "zip")):
        i = buf.find(sig)
        while i != -1:
            if i % BLOCK == 0:
                if kind == "roi":
                    save(pos + i, 65536, "roi")
                else:
                    nlen = struct.unpack_from("<H", buf, i + 26)[0] if i + 30 <= len(buf) else 0
                    name = buf[i + 30:i + 30 + nlen]
                    if name.lower().endswith(b".roi"):
                        save(pos + i, OVERLAP, "zip")
            i = buf.find(sig, i + 1)
    pos += len(buf)
    if (pos // CHUNK) % 40 == 0:
        el = time.time() - t0
        log.write(f"{pos / size:6.1%}  {pos >> 30} GiB  {el / 60:.0f} min  hits {hits}\n")

log.write(f"done {time.strftime('%F %T')} hits {hits} in {(time.time() - t0) / 60:.0f} min\n")
for root, dirs, files in os.walk(out):
    for n in dirs + files:
        os.chown(os.path.join(root, n), 1000, 1000)
os.chown(out, 1000, 1000)
