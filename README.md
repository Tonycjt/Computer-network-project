# CDN and Load Balancing Simulation

A small simulation of a content delivery network (CDN). A viewer requests the same file three times: through the East edge, East again, then the West edge. Each edge cache keeps its own copy. On a cache miss, the edge fetches the file through a load balancer that alternates between two origin servers.

All programs run on one computer (`127.0.0.1`) and talk to each other over TCP.

## Requirements

- Python 3.6 or newer
- No extra packages (standard library only)

## Files

| File | Role | Port |
|---|---|---|
| `origin.py` | Origin server that serves `content/segment1.txt` (run twice: A and B) | 9101, 9102 |
| `load_balancer.py` | Sends each request to origin A or B, taking turns | 9000 |
| `edge.py` | Edge cache that replies HIT from its cache or MISS after fetching (run twice: East and West) | 8001, 8002 |
| `client.py` | Viewer that sends the three requests and prints the results | — |
| `content/segment1.txt` | The sample "video segment" | — |

## How to run

Open **six terminal windows**, `cd` into the project folder in each one, and run these commands **in this order**, one per terminal:

```
python origin.py A 9101
python origin.py B 9102
python load_balancer.py
python edge.py East 8001
python edge.py West 8002
python client.py
```

Start `client.py` last, after the other five are running. On macOS or Linux, use `python3` if `python` doesn't point to Python 3.

## Expected output

The client should print:

```
Request 1 - East
Status: MISS
Content: This is the first video segment.

Request 2 - East
Status: HIT
Content: This is the first video segment.

Request 3 - West
Status: MISS
Content: This is the first video segment.
```

In the other windows:

- **Origin A** logs request 1. **Origin B** logs request 3.
- **Request 2 adds no origin log entry**, because East answers from its cache.
- The **load balancer** log shows Origin A, then Origin B.

## Running it again

The edges keep their caches and the balancer remembers whose turn is next for as long as they run. To repeat the demo from a clean state, close all the terminal windows and start the programs again in the order above. (`Ctrl+C` works on macOS and Linux, but on Windows it may not stop a server that is waiting for a connection.)

## Message format

Every message is one UTF-8 line ending in `\n`, with one request per TCP connection.

- Request (every hop): `GET segment1.txt`
- Origin or balancer reply: `OK <text>` or `ERR <reason>`
- Edge reply to the client: `HIT <text>`, `MISS <text>`, or `ERR <reason>`
