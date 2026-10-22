import os
from dotenv import load_dotenv
from neuprint import Client, fetch_neurons, fetch_adjacencies

load_dotenv(".env")
token = os.getenv("neuprint_key")

if not token:
    raise ValueError("neuprint_key not found in .env")

client = Client(
    "https://neuprint.janelia.org",
    dataset="male-cns:v1.0",
    token=token
)

neuron_name = "DNge104"

# Retrieve neuron information
neurons, synapse_distribution = fetch_neurons(neuron_name)

print("\n=== NEURON INFORMATION ===")
print(neurons[["bodyId", "type", "instance", "pre", "post"]].to_string(index=False))

# Retrieve outgoing connections
outgoing_neurons, outgoing_connections = fetch_adjacencies(
    sources=neuron_name,
    targets=None,
    omit_rois=True
)

# Retrieve incoming connections
incoming_neurons, incoming_connections = fetch_adjacencies(
    sources=None,
    targets=neuron_name,
    omit_rois=True
)

# Display outgoing connections
print("\n=== OUTGOING CONNECTIONS ===")
print(f"Total connections: {len(outgoing_connections)}")
print(outgoing_connections.head(20).to_string(index=False))

# Display incoming connections
print("\n=== INCOMING CONNECTIONS ===")
print(f"Total connections: {len(incoming_connections)}")
print(incoming_connections.head(20).to_string(index=False))

print("\n=== COLUMN NAMES ===")
print("Outgoing:", outgoing_connections.columns.tolist())
print("Incoming:", incoming_connections.columns.tolist())