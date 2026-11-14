"""
Connectome Edge Verification Script (SW7)
Drosophila-Inspired Sustainable Route Selection Project

Connects to Janelia neuPrint (dataset male-cns:v1.0) and verifies connectivity
for candidate edges E5 through E9:
- E5: PFN subtypes -> hDeltaB
- E6: E-PG -> PFL3
- E7: FC2 (FC2A, FC2B, FC2C) -> PFL3
- E8: hDeltaB -> PFL3
- E9: PFL3 -> DNa02
- E10: PFL3 -> DNa03
- E11: PFL2 -> DNa03
- E12: DNa03 -> DNa02

Usage:
  python connectome_verify_edges.py discover
  python connectome_verify_edges.py verify [--output edges_verified.csv]
"""

import os
import sys
import argparse
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv, find_dotenv

# Load .env
load_dotenv(find_dotenv(usecwd=True))
token = os.getenv("neuprint_key") or os.getenv("NEUPRINT_KEY")


def get_neuprint_client():
    """Initialize and return neuPrint client."""
    from neuprint import Client

    if not token or not token.strip():
        raise ValueError("neuprint_key not found in .env. Please set neuprint_key.")

    return Client(
        "https://neuprint.janelia.org",
        dataset="male-cns:v1.0",
        token=token
    )


TARGET_EDGES = [
    {
        "edge_id": "E5",
        "source_types": ["PFNa", "PFNd", "PFNm_a", "PFNm_b", "PFNp_a", "PFNp_b", "PFNp_c", "PFNp_d", "PFNp_e", "PFNv"],
        "target_types": ["hDeltaB"],
        "literature_note": "Transforming body- to world-centric coordinates (Lyu, Abbott & Maimon 2022)"
    },
    {
        "edge_id": "E6",
        "source_types": ["EPG"],
        "target_types": ["PFL3"],
        "literature_note": "Heading representation input to steering neurons (Westeinde et al. 2024)"
    },
    {
        "edge_id": "E7",
        "source_types": ["FC2A", "FC2B", "FC2C"],
        "target_types": ["PFL3"],
        "literature_note": "Goal direction input to steering neurons (Mussells Pires et al. 2024)"
    },
    {
        "edge_id": "E8",
        "source_types": ["hDeltaB"],
        "target_types": ["PFL3"],
        "literature_note": "Fan-shaped body vector-to-steering columnar synapse (Hulse et al. 2021 eLife; Westeinde et al. 2024 Nature)"
    },
    {
        "edge_id": "E9",
        "source_types": ["PFL3"],
        "target_types": ["DNa02"],
        "literature_note": "Descending steering command to motor circuits (Rayshubskiy et al. 2024/2025)"
    },
    {
        "edge_id": "E10",
        "source_types": ["PFL3"],
        "target_types": ["DNa03"],
        "literature_note": "PFL3 input to the indirect steering pathway (Westeinde et al. 2024; hemibrain, not male-cns)"
    },
    {
        "edge_id": "E11",
        "source_types": ["PFL2"],
        "target_types": ["DNa03"],
        "literature_note": "PFL2 gain pathway via DNa03 (Westeinde et al. 2024; hemibrain, not male-cns)"
    },
    {
        "edge_id": "E12",
        "source_types": ["DNa03"],
        "target_types": ["DNa02"],
        "literature_note": "Proposed descending-neuron relay; verify independently in male-cns:v1.0"
    }
]


def run_discover():
    """Discover neuron counts and available type identifiers in male-cns:v1.0."""
    from neuprint import fetch_custom

    client = get_neuprint_client()
    print("=== neuPrint male-cns:v1.0 Type Discovery ===")

    query_types = ["EPG", "PFL3", "PFL2", "FC2A", "FC2B", "FC2C", "hDeltaB", "DNa02", "DNa03", "PFNa", "PFNd", "PFNv"]
    for t in query_types:
        cypher = f"MATCH (n:Neuron) WHERE n.type STARTS WITH '{t}' RETURN n.type as type, count(n) as count ORDER BY count DESC"
        df = fetch_custom(cypher, client=client)
        if not df.empty:
            for _, row in df.iterrows():
                print(f"  Type: {row['type']:<15} Count: {row['count']}")
        else:
            print(f"  Type: {t:<15} [No exact matches found]")


def run_verify(output_csv: str = "connectome_edges_verified.csv"):
    """Verify edges E5-E9 and write results to a timestamped CSV."""
    from neuprint import fetch_adjacencies

    client = get_neuprint_client()
    query_date = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    results = []

    print(f"\nVerifying edges against Janelia male-cns:v1.0 on {query_date}...")

    for edge in TARGET_EDGES:
        eid = edge["edge_id"]
        src_list = edge["source_types"]
        tgt_list = edge["target_types"]
        note = edge["literature_note"]

        src_str = ", ".join(src_list)
        tgt_str = ", ".join(tgt_list)
        print(f"\nQuerying {eid}: [{src_str}] -> [{tgt_str}]...")

        edge_count = 0
        weight_sum = 0
        all_pre_bodies = set()
        all_post_bodies = set()
        query_errors = []

        for src in src_list:
            for tgt in tgt_list:
                try:
                    _, adj = fetch_adjacencies(
                        sources=src,
                        targets=tgt,
                        omit_rois=True,
                        client=client
                    )
                    if not adj.empty:
                        edge_count += len(adj)
                        if "weight" in adj.columns:
                            weight_sum += int(adj["weight"].sum())
                        if "bodyId_pre" in adj.columns:
                            all_pre_bodies.update(adj["bodyId_pre"].tolist())
                        if "bodyId_post" in adj.columns:
                            all_post_bodies.update(adj["bodyId_post"].tolist())
                except Exception as e:
                    query_errors.append(f"{src} -> {tgt}: {type(e).__name__}: {e}")
                    print(f"  Note: {src} -> {tgt} error: {e}")

        status = "Verified" if edge_count > 0 else ("Uncertain (query error)" if query_errors else "Not found in dataset")

        results.append({
            "Edge ID": eid,
            "Source Types": src_str,
            "Target Types": tgt_str,
            "Dataset": "male-cns:v1.0",
            "Query Date": query_date,
            "Connection Status": status,
            "Total Cell-Pair Edges": edge_count,
            "Total Synapses (weight sum)": weight_sum,
            "Unique Sources (Pre)": len(all_pre_bodies),
            "Unique Targets (Post)": len(all_post_bodies),
            "Query Errors": " | ".join(query_errors),
            "Literature Note": note
        })
        print(f"  -> {status}: {edge_count} cell-pair edges, {weight_sum} synapses (Sources: {len(all_pre_bodies)}, Targets: {len(all_post_bodies)})")

    out_df = pd.DataFrame(results)
    out_path = Path(__file__).resolve().parent / output_csv
    out_df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"\nVerification results saved to: {out_path}")
    return out_df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Verify connectome edges in male-cns:v1.0")
    parser.add_argument("action", choices=["discover", "verify"], default="verify", nargs="?")
    parser.add_argument("--output", default="connectome_edges_verified.csv", help="Output CSV filename")
    args = parser.parse_args()

    if args.action == "discover":
        run_discover()
    else:
        run_verify(args.output)
