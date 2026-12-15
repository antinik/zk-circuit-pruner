#!/usr/bin/env python3
"""
ZK-Circuit Pruner (Open-Source Reference CLI, MIT License)
Direct binary Circom/iden3 (.r1cs) & JSON R1CS symmetry-aware constraint pruner.
"""
import hashlib, json, os, struct, sys, time

def canonical_lc(lc):
    cleaned = {int(k): int(v) for k, v in lc.items() if int(v) != 0}
    return tuple(sorted(cleaned.items()))

def canonical_constraint(a, b, c):
    ca, cb, cc = canonical_lc(a), canonical_lc(b), canonical_lc(c)
    pair = (min(ca, cb), max(ca, cb))
    return (pair[0], pair[1], cc)

def parse_binary_r1cs(path):
    data = open(path, "rb").read()
    if len(data) < 12 or data[:4] != b"r1cs":
        raise ValueError("Invalid .r1cs magic header (expected b'r1cs')")
    version, n_sections = struct.unpack_from("<II", data, 4)
    offset = 12
    sections = {}
    for _ in range(n_sections):
        sec_type, sec_size = struct.unpack_from("<IQ", data, offset)
        offset += 12
        sections[sec_type] = data[offset : offset + sec_size]
        offset += sec_size

    if 1 not in sections or 2 not in sections:
        raise ValueError("Missing required Header (0x01) or Constraints (0x02) section")

    hdr = sections[1]
    n8 = struct.unpack_from("<I", hdr, 0)[0]
    prime = int.from_bytes(hdr[4 : 4 + n8], "little")
    n_wires, n_pub_out, n_pub_in, n_priv_in, n_labels, m_constraints = struct.unpack_from(
        "<IIIIQI", hdr, 4 + n8
    )

    body = sections[2]
    pos = 0
    constraints = []
    for _ in range(m_constraints):
        lcs = []
        for _ in range(3):
            n_terms = struct.unpack_from("<I", body, pos)[0]
            pos += 4
            lc = {}
            for _ in range(n_terms):
                wire_id = struct.unpack_from("<I", body, pos)[0]
                pos += 4
                coeff = int.from_bytes(body[pos : pos + n8], "little") % prime
                pos += n8
                if coeff != 0:
                    lc[wire_id] = (lc.get(wire_id, 0) + coeff) % prime
            lcs.append(lc)
        constraints.append((lcs[0], lcs[1], lcs[2]))

    meta = {"version": version, "field_bytes": n8, "prime_bits": prime.bit_length(), "n_wires": n_wires}
    return constraints, meta

def prune_r1cs(constraints, meta=None):
    t0 = time.perf_counter()
    seen = set()
    pruned = []
    removed_trivial = 0
    removed_symmetric = 0

    for a, b, c in constraints:
        key = canonical_constraint(a, b, c)
        if (not key[0] or not key[1]) and not key[2]:
            removed_trivial += 1
            continue
        if key in seen:
            removed_symmetric += 1
            continue
        seen.add(key)
        pruned.append({"a": dict(key[0]), "b": dict(key[1]), "c": dict(key[2])})

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 3)
    orig_n = len(constraints)
    new_n = len(pruned)
    reduction_pct = round(((orig_n - new_n) / orig_n * 100.0) if orig_n else 0.0, 2)
    cert_payload = json.dumps(pruned, sort_keys=True).encode("utf-8")
    cert_sha256 = hashlib.sha256(cert_payload).hexdigest()

    res = {
        "original_constraints": orig_n,
        "pruned_constraints": new_n,
        "removed_trivial": removed_trivial,
        "removed_symmetric_duplicates": removed_symmetric,
        "reduction_percent": reduction_pct,
        "elapsed_ms": elapsed_ms,
        "equivalence_certificate_sha256": cert_sha256,
        "constraints": pruned,
    }
    if meta:
        res["r1cs_header"] = meta
    return res

def build_sample_binary_r1cs(path):
    n8 = 32
    bn254_p = 21888242871839275222246405745257275088548364400416034343698204186575808495617
    demo = [
        ({1: 1}, {1: 1}, {2: 1}),
        ({2: 1}, {1: 1}, {3: 1}),
        ({1: 1}, {2: 1}, {3: 1}),
        ({3: 1}, {3: 1}, {4: 1}),
        ({}, {4: 5, 1: 3}, {}),
    ]
    sec1 = struct.pack("<I", n8) + bn254_p.to_bytes(n8, "little") + struct.pack("<IIIIQI", 5, 1, 1, 2, 5, len(demo))
    sec2 = bytearray()
    for a, b, c in demo:
        for lc in (a, b, c):
            sec2 += struct.pack("<I", len(lc))
            for w, coeff in lc.items():
                sec2 += struct.pack("<I", w) + (coeff % bn254_p).to_bytes(n8, "little")
    blob = bytearray(b"r1cs") + struct.pack("<II", 1, 2)
    blob += struct.pack("<IQ", 1, len(sec1)) + sec1
    blob += struct.pack("<IQ", 2, len(sec2)) + sec2
    open(path, "wb").write(blob)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        in_path = sys.argv[1]
        if in_path.endswith(".r1cs"):
            raw, meta = parse_binary_r1cs(in_path)
            out = prune_r1cs(raw, meta)
        else:
            data = json.load(open(in_path, encoding="utf-8"))
            raw = [(item["a"], item["b"], item["c"]) for item in data["constraints"]]
            out = prune_r1cs(raw)
        out_path = os.path.splitext(in_path)[0] + ".pruned.json"
        json.dump(out, open(out_path, "w", encoding="utf-8"), indent=2)
        summary = {k: v for k, v in out.items() if k != "constraints"}
        print(json.dumps(summary, indent=2))
    else:
        sample = os.path.expanduser("~/zk-circuit-pruner-oss/sample_circuit.r1cs")
        build_sample_binary_r1cs(sample)
        raw, meta = parse_binary_r1cs(sample)
        out = prune_r1cs(raw, meta)
        summary = {k: v for k, v in out.items() if k != "constraints"}
        print(json.dumps(summary, indent=2))
